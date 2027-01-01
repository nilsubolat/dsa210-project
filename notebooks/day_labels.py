"""
Exam weeks: which unit (week) every term day belongs to, and how many exams that unit has.

Used by notebooks 02, 03, 04 and 05, so all of them use exactly the same definitions.

Definitions (decided on 31 December 2026 and 1 January 2027):
  - Unit: every calendar week (Monday-Sunday) of a fall or spring term is one unit.
    The finals period of a term is one unit (it spreads over two or three calendar weeks).
  - Public holidays stay in (for me they are ordinary days).
  - Units with fewer than 4 days are dropped (cut-off weeks at the start or end of a term).
  - Exam count: number of midterms in the week. A finals period counts as 6 exams,
    because I usually had about six finals within ten days.
  - Groups: '0', '1', '2+' midterms, or 'finals'.
  - Post-exam week: a midterm-free week that comes right after a week with at least one midterm.
  - Summer terms are left out (no exam dates).
"""

import numpy as np
import pandas as pd

FINALS_LOAD = 6
GROUPS = ["0", "1", "2+", "finals"]


def week_units(dates, exams, calendar, min_days=4, finals_load=FINALS_LOAD):
    """Return one row per term day (only days in `dates`) with its unit and exam count.

    Columns: date, term, unit, unit_start, is_finals, exams_in_unit, exam_load, group, is_post
    """
    days = pd.DataFrame({"date": pd.to_datetime(pd.Series(dates)).dt.normalize().drop_duplicates()})
    terms = calendar[~calendar["term"].str.contains("Summer")]

    parts = []
    for _, t in terms.iterrows():
        d = days[days["date"].between(t["classes_start"], t["finals_end"])].copy()
        if d.empty:
            continue
        d["term"] = t["term"]
        d["is_finals"] = d["date"] >= t["finals_start"]
        monday = d["date"] - pd.to_timedelta(d["date"].dt.weekday, unit="D")
        d["unit_start"] = monday.where(~d["is_finals"], t["finals_start"])
        d["unit"] = (t["term"] + " " + d["unit_start"].dt.strftime("%Y-%m-%d")
                     + np.where(d["is_finals"], " finals", ""))
        parts.append(d)
    d = pd.concat(parts, ignore_index=True)

    midterms = pd.to_datetime(exams.loc[exams["type"].eq("midterm"), "date"]).dropna().dt.normalize()
    d["exams_today"] = d["date"].map(midterms.value_counts()).fillna(0).astype(int)

    d = d[d.groupby("unit")["date"].transform("size") >= min_days].copy()
    d["exams_in_unit"] = d["unit"].map(d.groupby("unit")["exams_today"].sum())
    d["exam_load"] = np.where(d["is_finals"], finals_load, d["exams_in_unit"])
    d["group"] = np.select([d["is_finals"], d["exams_in_unit"] == 0, d["exams_in_unit"] == 1],
                           ["finals", "0", "1"], "2+")

    weeks = (d[~d["is_finals"]].groupby("unit")
               .agg(term=("term", "first"), start=("unit_start", "first"), exams=("exams_in_unit", "first"))
               .reset_index())
    had_exam = set(zip(weeks.loc[weeks["exams"] > 0, "term"], weeks.loc[weeks["exams"] > 0, "start"]))
    weeks["is_post"] = [(t, s - pd.Timedelta(days=7)) in had_exam and e == 0
                        for t, s, e in zip(weeks["term"], weeks["start"], weeks["exams"])]
    d["is_post"] = d["unit"].map(weeks.set_index("unit")["is_post"]).eq(True)

    return d[["date", "term", "unit", "unit_start", "is_finals", "exams_in_unit",
              "exam_load", "group", "is_post"]].reset_index(drop=True)


def add_relative(days, cols):
    """Add rel_<col>: each day divided by the mean day of the midterm-free weeks of the same term.

    1.0 = a day in a quiet week of that term. This removes inflation and allowance changes.
    `days` needs the columns 'term' and 'group' (from week_units).
    """
    days = days.copy()
    base = days[days["group"] == "0"].groupby("term")[list(cols)].mean()
    for c in cols:
        days[f"rel_{c}"] = days[c] / days["term"].map(base[c]).replace(0, np.nan)
    return days
