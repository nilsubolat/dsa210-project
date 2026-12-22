"""
Labels every day by where it falls in the academic calendar.

Used by notebook 02 (main labels) and notebook 03 (main analysis and robustness checks),
so both use exactly the same definitions.
"""

import numpy as np
import pandas as pd

PERIOD_ORDER = ["regular", "exam", "post_exam"]


def label_days(dates, exams, calendar, holidays, exam_window=3, post_window=3, include_finals=True):
    """Return a DataFrame with one row per date: term, period, is_finals.

    dates          : sequence of days (continuous range)
    exams          : DataFrame with a 'date' column (midterm dates; finals rows may be empty)
    calendar       : academic calendar (term, classes_start, finals_start, finals_end)
    holidays       : DataFrame with 'start' and 'end'
    exam_window    : days before a midterm that count as exam period (the exam day is always included)
    post_window    : days after an exam period that count as post-exam
    include_finals : if False, finals weeks are left out of the comparison (label 'finals_excluded')

    Periods:
      exam        : exam_window days before a dated exam + the exam day, and the finals week itself
      post_exam   : post_window days after a run of exam days, inside the term
      holiday     : public holidays and spring break inside the term
      regular     : any other day of a fall or spring term
      post_finals : days right after the finals (outside the term, not compared)
      break       : summer, winter break and other days outside the terms
    """
    days = pd.DataFrame({"date": pd.to_datetime(pd.Series(dates)).reset_index(drop=True)})
    main_terms = calendar[~calendar["term"].str.contains("Summer")]

    days["term"] = None
    for _, t in main_terms.iterrows():
        days.loc[days["date"].between(t["classes_start"], t["finals_end"]), "term"] = t["term"]
    in_term = days["term"].notna()

    finals = pd.Series(False, index=days.index)
    for _, t in main_terms.iterrows():
        finals |= days["date"].between(t["finals_start"], t["finals_end"])

    exam_day = pd.Series(False, index=days.index)
    for d in pd.to_datetime(exams["date"]).dropna():
        exam_day |= days["date"].between(d - pd.Timedelta(days=exam_window), d)
    if include_finals:
        exam_day |= finals

    post_day = pd.Series(False, index=days.index)
    run_ends = days.index[exam_day & ~exam_day.shift(-1, fill_value=False)]
    for i in run_ends:
        post_day.iloc[i + 1: i + 1 + post_window] = True
    post_day &= ~exam_day

    holiday_day = pd.Series(False, index=days.index)
    for _, h in holidays.iterrows():
        holiday_day |= days["date"].between(h["start"], h["end"])

    days["period"] = "break"
    days.loc[in_term, "period"] = "regular"
    days.loc[in_term & holiday_day, "period"] = "holiday"
    days.loc[in_term & post_day, "period"] = "post_exam"
    days.loc[in_term & exam_day, "period"] = "exam"
    days.loc[post_day & ~in_term, "period"] = "post_finals"
    if not include_finals:
        days.loc[finals, "period"] = "finals_excluded"
    days["is_finals"] = finals
    return days


def add_relative(days, cols=("total", "food_coffee")):
    """Divide each day by the mean of the regular days of the same term (inflation and allowance)."""
    days = days.copy()
    base = days[days["period"] == "regular"].groupby("term")[list(cols)].mean()
    for c in cols:
        mean = days["term"].map(base[c]).replace(0, np.nan)
        days[f"rel_{c}"] = days[c] / mean
    return days


def episodes(days, period):
    """Number the runs of consecutive days that have the given period (one exam period = one episode)."""
    is_p = (days["period"] == period).values
    starts = is_p & ~np.r_[False, is_p[:-1]]
    ep = np.cumsum(starts)
    return pd.Series(np.where(is_p, ep, 0), index=days.index)
