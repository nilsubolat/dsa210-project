"""
Akbank PDF ekstrelerini tabloya çeviren yardımcı fonksiyonlar.

- Banka kartı (vadesiz hesap) "Hesap Hareketleri" PDF'leri
- Kredi kartı (Wings) aylık hesap özetleri

Kredi kartı PDF'lerindeki metin EBCDIC (IBM cp037) kodlamasıyla yazılmış.
Bu yüzden karakterler önce cp037 ile çözülüyor. İ, ı, ş, ğ gibi bazı
Türkçe harfler PDF'te metin olarak bulunmadığı için isimlerde eksik
görünebilir (örnek: "GZELLK SALONU"). Tarih, tutar ve bölüm başlıkları
bundan etkilenmiyor.
"""

import re
from pathlib import Path

import pandas as pd
import pymupdf

# ---------------------------------------------------------------------------
# Ortak: PDF sayfasını satırlara çevirme
# ---------------------------------------------------------------------------

# Kredi kartı PDF'lerinde Türkçe harflere denk gelen, metin olarak
# anlamsız kodlar. Bunları boşluk yerine hiç yazmıyoruz.
_KK_ATLA = {0x01, 0x3D, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE, 0xAF, 0xB0, 0xB1, 0xB2,
            0xB3, 0xB4, 0xB5, 0xB6, 0xB7, 0xB8, 0xBC, 0xBD, 0xBE, 0xBF, 0xCA}


def _kk_karakter(c):
    o = ord(c)
    if o in _KK_ATLA:
        return ""
    if o < 256:
        return bytes([o]).decode("cp037")
    return ""


def sayfa_satirlari(sayfa, karakter_cevir=None, y_tolerans=2.0, bosluk=2.5):
    """Sayfadaki karakterleri konumlarına göre satırlara dizer."""
    karakterler = []
    for blok in sayfa.get_text("rawdict")["blocks"]:
        for satir in blok.get("lines", []):
            for span in satir["spans"]:
                for ch in span["chars"]:
                    c = ch["c"] if karakter_cevir is None else karakter_cevir(ch["c"])
                    if c == "":
                        continue
                    x0, y0, x1, _ = ch["bbox"]
                    karakterler.append((y0, x0, x1, c))
    karakterler.sort()

    gruplar = []  # [(y, [(x0, x1, c), ...])]
    for y, x0, x1, c in karakterler:
        if gruplar and abs(gruplar[-1][0] - y) <= y_tolerans:
            gruplar[-1][1].append((x0, x1, c))
        else:
            gruplar.append((y, [(x0, x1, c)]))

    satirlar = []
    for _, kars in gruplar:
        kars.sort()
        metin, onceki_x1 = "", None
        for x0, x1, c in kars:
            if onceki_x1 is not None and x0 - onceki_x1 > bosluk:
                metin += " "
            metin += c
            onceki_x1 = x1
        metin = re.sub(r"\s+", " ", metin).strip()
        if metin:
            satirlar.append(metin)
    return satirlar


# ---------------------------------------------------------------------------
# Banka kartı (vadesiz hesap hareketleri)
# ---------------------------------------------------------------------------

_BANKA_SATIR = re.compile(
    r"^(\d{2}\.\d{2}\.\d{4}) (\d{2}:\d{2}) (\d{2}\.\d{2}\.\d{4}) (\d+) "
    r"([\d.]+,\d{2}) (-?[\d.]+,\d{2}) ([AB]) ?(.*)$"
)
_BANKA_GORMEZDEN_GEL = re.compile(
    r"^(AKBANK T\.A\.Ş|TARİH SAAT|HESAP HAREKETLERİ|Tarih :|Düzenleyen Şube|"
    r"Hesap Şube|Hesap No|Döviz|\d+ / \d+$)"
)


def _tr_sayi(s):
    """'1.234,56' -> 1234.56"""
    return float(s.replace(".", "").replace(",", "."))


def banka_tipi(aciklama, yon):
    a = aciklama.upper()
    if "-KMV" in a:
        return "kmv_vergisi"            # yurt dışı harcama vergisi (küçük tutar)
    if "XXXX" in a:
        if yon == "A":
            return "kart_iade"          # karta iade
        return "kart_harcama"
    if re.search(r"BSMV|KOMİSYON|KOMISYON|MASRAF|HVL KOM", a):
        return "banka_ucreti"
    if a.startswith("HAV.AKÖDE"):
        return "okul_karti"             # okul kartına (SU kart) yüklenen para
    if re.match(r"^(HAV\.|FAST:|EFT|\d+-|NİLSU BOLAT|00000\d+ P YATIRMA)", a) or "MAAŞ" in a:
        return "transfer"
    if "NDIRIM" in a or "NDİRİM" in a or "ALACAK TUTARI" in a:
        return "banka_iade"
    return "diger"


def banka_pdf_oku(yol):
    """Bir banka hesap hareketleri PDF'ini DataFrame'e çevirir."""
    doc = pymupdf.open(yol)
    kayitlar, son = [], None
    for sayfa in doc:
        for satir in sayfa_satirlari(sayfa):
            m = _BANKA_SATIR.match(satir)
            if m:
                tarih, saat, valor, fis, tutar, bakiye, yon, aciklama = m.groups()
                son = dict(tarih=tarih, saat=saat, valor=valor, fis_no=fis,
                           tutar=_tr_sayi(tutar), bakiye=_tr_sayi(bakiye),
                           yon=yon, aciklama=aciklama)
                kayitlar.append(son)
            elif _BANKA_GORMEZDEN_GEL.match(satir):
                son = None              # sayfa başlığı/altı: devam satırı değil
            elif son is not None:
                son["aciklama"] = (son["aciklama"] + " " + satir).strip()
    doc.close()

    df = pd.DataFrame(kayitlar)
    if df.empty:
        return df
    df["tarih"] = pd.to_datetime(df["tarih"], format="%d.%m.%Y")
    df["valor"] = pd.to_datetime(df["valor"], format="%d.%m.%Y")
    df["aciklama"] = df["aciklama"].str.replace(r"\s+", " ", regex=True)
    df["tip"] = [banka_tipi(a, y) for a, y in zip(df["aciklama"], df["yon"])]
    df["kaynak"] = "banka_karti"
    df["dosya"] = Path(yol).name
    return df


def banka_bakiye_kontrolu(df):
    """Bakiye zinciri tutuyor mu? Satır atlanmış ya da yanlış okunmuşsa yakalar.

    PDF'te en yeni işlem en üstte. Aynı anda olan işlemlerde sıra karışabildiği
    için birkaç uyuşmazlık normal olabilir; çok sayıda varsa okuma hatalıdır.
    """
    d = df.iloc[::-1].reset_index(drop=True)  # eskiden yeniye
    isaret = d["yon"].map({"A": 1, "B": -1})
    beklenen = d["bakiye"].shift(1) + isaret * d["tutar"]
    fark = (beklenen - d["bakiye"]).abs()
    return int((fark.iloc[1:] > 0.011).sum())


# ---------------------------------------------------------------------------
# Kredi kartı (aylık hesap özeti)
# ---------------------------------------------------------------------------

_KK_TARIH = re.compile(r"^(\d{2}/\d{2}/\d{4}) (.*)$")
_KK_TUTAR = re.compile(r"(\d{1,3}(?:,\d{3})*\.\d{2})(\(-\))?")
_KK_TAKSIT = re.compile(r"\((\d{1,3}(?:,\d{3})*\.\d{2}) TL\)\s*(\d+)/(\d+)\.?\s*taksit", re.I)
_KK_DONEM = re.compile(r"Ekstre D.nemi (\d{2}/\d{2}/\d{4})-(\d{2}/\d{2}/\d{4})")
_KK_KESIM = re.compile(r"Hesap Kesim Tarihi (\d{2}/\d{2}/\d{4})")


def _us_sayi(s):
    """'1,234.56' -> 1234.56"""
    return float(s.replace(",", ""))


def kk_pdf_oku(yol):
    """Bir kredi kartı hesap özeti PDF'ini DataFrame'e çevirir.

    'sahip' sütunu: 'nilsu' (Ek Kart bölümü), 'anne' (ana kart bölümü)
    ya da 'yok' (önceki dönem bakiyesi, ödemeler gibi bölüm öncesi satırlar).
    """
    doc = pymupdf.open(yol)
    kayitlar, sahip = [], "yok"
    donem_bas = donem_son = kesim = None

    for sayfa in doc:
        for satir in sayfa_satirlari(sayfa, karakter_cevir=_kk_karakter):
            if donem_bas is None and (m := _KK_DONEM.search(satir)):
                donem_bas, donem_son = m.groups()
            if kesim is None and (m := _KK_KESIM.search(satir)):
                kesim = m.group(1)

            if "Harcamalar" in satir and "****" in satir:
                sahip = "nilsu" if "Ek Kart" in satir else "anne"
                continue

            m = _KK_TARIH.match(satir)
            if not m:
                continue
            tarih, geri = m.groups()

            taksit = _KK_TAKSIT.search(geri)
            # Taksit açıklamasındaki "(1,705.00 TL)" toplam tutardır, onu atla
            arama_metni = geri[taksit.end():] if taksit else geri
            tutarlar = list(_KK_TUTAR.finditer(arama_metni))
            if not tutarlar:
                continue
            ilk = tutarlar[0]
            tutar = _us_sayi(ilk.group(1))
            if ilk.group(2):            # "(-)" -> alacak / iade / ödeme
                tutar = -tutar
            aciklama = geri[: (taksit.start() if taksit else geri.find(ilk.group(0)))].strip()

            kayit = dict(tarih=tarih, aciklama=aciklama, tutar=tutar, sahip=sahip,
                         taksit_no=None, taksit_sayisi=None, toplam_tutar=tutar)
            if taksit:
                kayit["toplam_tutar"] = _us_sayi(taksit.group(1))
                kayit["taksit_no"] = int(taksit.group(2))
                kayit["taksit_sayisi"] = int(taksit.group(3))
            kayitlar.append(kayit)
    doc.close()

    df = pd.DataFrame(kayitlar)
    if df.empty:
        return df
    df["tarih"] = pd.to_datetime(df["tarih"], format="%d/%m/%Y")
    df["aciklama"] = df["aciklama"].str.replace(r"\s+", " ", regex=True)
    df["tip"] = "kart_harcama"
    df.loc[df["tutar"] < 0, "tip"] = "alacak"
    df.loc[df["aciklama"].str.contains("deme|Teşekkür|Tesekkur", case=False)
           & (df["tutar"] < 0), "tip"] = "kart_odemesi"
    df["kaynak"] = "kredi_karti"
    df["dosya"] = Path(yol).name
    df["donem_bas"] = pd.to_datetime(donem_bas, format="%d/%m/%Y") if donem_bas else pd.NaT
    df["donem_son"] = pd.to_datetime(donem_son, format="%d/%m/%Y") if donem_son else pd.NaT
    df["hesap_kesim"] = pd.to_datetime(kesim, format="%d/%m/%Y") if kesim else pd.NaT
    return df


def kk_taksitleri_birlestir(df):
    """Taksitli alışverişi tek satıra indirir: işlem tarihinde, toplam tutarla.

    Aynı alışveriş her ay '1/3', '2/3', '3/3' diye tekrar eder. Tarih +
    açıklama + toplam tutar aynı olanlardan yalnızca biri tutulur.
    """
    taksitli = df["taksit_sayisi"].notna()
    tekil = (df[taksitli]
             .sort_values("taksit_no")
             .drop_duplicates(subset=["tarih", "aciklama", "toplam_tutar", "sahip"]))
    tekil = tekil.assign(tutar=tekil["toplam_tutar"])
    return (pd.concat([df[~taksitli], tekil])
              .sort_values("tarih")
              .reset_index(drop=True))
