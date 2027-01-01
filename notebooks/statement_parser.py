"""
Helpers that turn Akbank PDF statements into tables.

- Debit card (checking account) "Hesap Hareketleri" PDFs, one per year
- Credit card (Wings) monthly statements

The credit card PDFs store their text in EBCDIC (IBM cp037), so characters
are decoded with cp037 first. Some Turkish letters (İ, ı, ş, ğ) are not
stored as text in these PDFs and may be missing from merchant names
(e.g. "GZELLK SALONU"). Dates, amounts and section headers are not affected.
"""

import re
from pathlib import Path

import pandas as pd
import pymupdf

# ---------------------------------------------------------------------------
# Shared: turn a PDF page into text lines
# ---------------------------------------------------------------------------

# Codes in the credit card PDFs that stand for Turkish letters and carry
# no usable text. They are dropped.
_CC_SKIP = {0x01, 0x3D, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF, 0xB0, 0xB1, 0xB2,
            0xB3, 0xB4, 0xB5, 0xB6, 0xB7, 0xB8, 0xBC, 0xBD, 0xBE, 0xBF, 0xCA}


def _cc_char(c):
    o = ord(c)
    if o in _CC_SKIP:
        return ""
    if o < 256:
        return bytes([o]).decode("cp037")
    return ""


def page_lines(page, char_map=None, y_tol=2.0, gap=2.5):
    """Group the characters on a page into lines by their position."""
    chars = []
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                for ch in span["chars"]:
                    c = ch["c"] if char_map is None else char_map(ch["c"])
                    if c == "":
                        continue
                    x0, y0, x1, _ = ch["bbox"]
                    chars.append((y0, x0, x1, c))
    chars.sort()

    groups = []  # [(y, [(x0, x1, c), ...])]
    for y, x0, x1, c in chars:
        if groups and abs(groups[-1][0] - y) <= y_tol:
            groups[-1][1].append((x0, x1, c))
        else:
            groups.append((y, [(x0, x1, c)]))

    lines = []
    for _, cs in groups:
        cs.sort()
        text, prev_x1 = "", None
        for x0, x1, c in cs:
            if prev_x1 is not None and x0 - prev_x1 > gap:
                text += " "
            text += c
            prev_x1 = x1
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            lines.append(text)
    return lines


# ---------------------------------------------------------------------------
# Debit card (checking account transactions)
# ---------------------------------------------------------------------------

_BANK_ROW = re.compile(
    r"^(\d{2}\.\d{2}\.\d{4}) (\d{2}:\d{2}) (\d{2}\.\d{2}\.\d{4}) (\d+) "
    r"([\d.]+,\d{2}) (-?[\d.]+,\d{2}) ([AB]) ?(.*)$"
)
_BANK_IGNORE = re.compile(
    r"^(AKBANK T\.A\.Ş|TARİH SAAT|HESAP HAREKETLERİ|Tarih :|Düzenleyen Şube|"
    r"Hesap Şube|Hesap No|Döviz|\d+ / \d+$)"
)


def _tr_number(s):
    """'1.234,56' -> 1234.56"""
    return float(s.replace(".", "").replace(",", "."))


def bank_type(description, direction):
    """Classify a debit card row. direction: 'B' = money out, 'A' = money in."""
    d = description.upper()
    if "-KMV" in d:
        return "fx_tax"                 # tax on purchases abroad (small amounts)
    if "XXXX" in d:
        return "card_refund" if direction == "A" else "card_purchase"
    if re.search(r"BSMV|KOMİSYON|KOMISYON|MASRAF|HVL KOM", d):
        return "bank_fee"
    if d.startswith("HAV.AKÖDE"):
        return "school_card"            # money loaded onto the university card
    if re.match(r"^(HAV\.|FAST:|EFT|\d+-|NİLSU BOLAT|00000\d+ P YATIRMA)", d) or "MAAŞ" in d:
        return "transfer"
    if "NDIRIM" in d or "NDİRİM" in d or "ALACAK TUTARI" in d:
        return "bank_refund"
    return "other"


def read_bank_pdf(path):
    """Read one debit card (checking account) PDF into a DataFrame."""
    doc = pymupdf.open(path)
    rows, last = [], None
    for page in doc:
        for line in page_lines(page):
            m = _BANK_ROW.match(line)
            if m:
                date, time, value_date, receipt, amount, balance, direction, desc = m.groups()
                last = dict(date=date, time=time, value_date=value_date, receipt_no=receipt,
                            amount=_tr_number(amount), balance=_tr_number(balance),
                            direction=direction, description=desc)
                rows.append(last)
            elif _BANK_IGNORE.match(line):
                last = None             # page header/footer: not a continuation line
            elif last is not None:
                last["description"] = (last["description"] + " " + line).strip()
    doc.close()

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"], format="%d.%m.%Y")
    df["value_date"] = pd.to_datetime(df["value_date"], format="%d.%m.%Y")
    df["description"] = df["description"].str.replace(r"\s+", " ", regex=True)
    df["type"] = [bank_type(d, x) for d, x in zip(df["description"], df["direction"])]
    df["source"] = "debit_card"
    df["file"] = Path(path).name
    return df


def bank_balance_check(df):
    """Count rows where the running balance does not add up.

    Catches skipped or misread rows. The PDF lists the newest transaction
    first. 0 means every row was read correctly.
    """
    d = df.iloc[::-1].reset_index(drop=True)  # oldest first
    sign = d["direction"].map({"A": 1, "B": -1})
    expected = d["balance"].shift(1) + sign * d["amount"]
    diff = (expected - d["balance"]).abs()
    return int((diff.iloc[1:] > 0.011).sum())


# ---------------------------------------------------------------------------
# Credit card (monthly statement)
# ---------------------------------------------------------------------------

_CC_DATE = re.compile(r"^(\d{2}/\d{2}/\d{4}) (.*)$")
_CC_AMOUNT = re.compile(r"(\d{1,3}(?:,\d{3})*\.\d{2})(\(-\))?")
_CC_INSTALLMENT = re.compile(r"\((\d{1,3}(?:,\d{3})*\.\d{2}) TL\)\s*(\d+)/(\d+)\.?\s*taksit", re.I)
_CC_PERIOD = re.compile(r"Ekstre D.nemi (\d{2}/\d{2}/\d{4})-(\d{2}/\d{2}/\d{4})")
_CC_CUTOFF = re.compile(r"Hesap Kesim Tarihi (\d{2}/\d{2}/\d{4})")
# Purchases abroad: "(orjinal tutar12.50 EUR)" comes before the TL amount and must be skipped
_CC_ORIGINAL = re.compile(r"\(\s*or[iı]?j[iı]nal\s*tutar\s*:?\s*([\d.,]+)\s*([A-Z]{3})?\s*\)?", re.I)


def _us_number(s):
    """'1,234.56' -> 1234.56"""
    return float(s.replace(",", ""))


def read_cc_pdf(path):
    """Read one credit card statement PDF into a DataFrame.

    'owner' column: 'me' (supplementary card section), 'mother' (main card
    section) or 'none' (rows before any section, e.g. payments).
    """
    doc = pymupdf.open(path)
    rows, owner = [], "none"
    period_start = period_end = cutoff = None

    for page in doc:
        for line in page_lines(page, char_map=_cc_char):
            if period_start is None and (m := _CC_PERIOD.search(line)):
                period_start, period_end = m.groups()
            if cutoff is None and (m := _CC_CUTOFF.search(line)):
                cutoff = m.group(1)

            if "Harcamalar" in line and "****" in line:
                owner = "me" if "Ek Kart" in line else "mother"
                continue

            m = _CC_DATE.match(line)
            if not m:
                continue
            date, rest = m.groups()

            # purchases abroad: keep the original currency aside, use only the TL amount
            orig = _CC_ORIGINAL.search(rest)
            orig_amount = orig_currency = None
            if orig:
                orig_amount, orig_currency = orig.group(1), orig.group(2)
                rest = (rest[:orig.start()] + " " + rest[orig.end():]).strip()

            inst = _CC_INSTALLMENT.search(rest)
            # "(1,705.00 TL)" in an installment row is the total price: skip it
            search_in = rest[inst.end():] if inst else rest
            amounts = list(_CC_AMOUNT.finditer(search_in))
            if not amounts:
                continue
            first = amounts[0]
            amount = _us_number(first.group(1))
            if first.group(2):          # "(-)" -> credit / refund / payment
                amount = -amount
            desc = rest[: (inst.start() if inst else rest.find(first.group(0)))].strip()

            row = dict(date=date, description=desc, amount=amount, owner=owner,
                       installment_no=None, installment_count=None, total_amount=amount,
                       original_amount=orig_amount, original_currency=orig_currency)
            if inst:
                row["total_amount"] = _us_number(inst.group(1))
                row["installment_no"] = int(inst.group(2))
                row["installment_count"] = int(inst.group(3))
            rows.append(row)
    doc.close()

    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"], format="%d/%m/%Y")
    df["description"] = df["description"].str.replace(r"\s+", " ", regex=True)
    df["type"] = "card_purchase"
    df.loc[df["amount"] < 0, "type"] = "credit"
    df.loc[df["description"].str.contains("deme|Teşekkür|Tesekkur", case=False)
           & (df["amount"] < 0), "type"] = "card_payment"
    df["source"] = "credit_card"
    df["file"] = Path(path).name
    df["period_start"] = pd.to_datetime(period_start, format="%d/%m/%Y") if period_start else pd.NaT
    df["period_end"] = pd.to_datetime(period_end, format="%d/%m/%Y") if period_end else pd.NaT
    df["statement_date"] = pd.to_datetime(cutoff, format="%d/%m/%Y") if cutoff else pd.NaT
    return df


def merge_installments(df):
    """Keep each installment purchase once: on its purchase date, at full price.

    The same purchase repeats every month as '1/3', '2/3', '3/3'. Rows with
    the same date, description, total price and owner are kept only once.
    """
    has_inst = df["installment_count"].notna()
    single = (df[has_inst]
              .sort_values("installment_no")
              .drop_duplicates(subset=["date", "description", "total_amount", "owner"]))
    single = single.assign(amount=single["total_amount"])
    return (pd.concat([df[~has_inst], single])
              .sort_values("date")
              .reset_index(drop=True))
