# Exam Season on My Bank Statement

**How does my spending change around exams?**
DSA210 Introduction to Data Science · Sabancı University · Fall 2026

---

## Summary

I expected exams to change how much I spend, what I spend it on, and how much and how late I text. Four years of my own bank data and WhatsApp messages say they don't: **my spending and my messaging are remarkably stable around exams.** None of the five hypotheses was supported, and every result held in the robustness checks. If exams change anything, it is *when* during the day things happen: on exam days I start spending earlier and skip the usual lunchtime purchases, and I send more messages around midnight before an exam (exploratory findings).

## Motivation

Exams change how I sleep, eat and spend my days. This project asks whether they also change how I spend my money and how I communicate. I use four years of my own bank transactions, my own WhatsApp messages and my own exam calendar to compare the days around exams with regular weeks of the term.

## Research questions and hypotheses

The hypotheses below were written **before** I looked at the data.

| | Research question | Hypothesis |
|---|---|---|
| **RQ1** | Do I spend more or less during exam periods? | **H1:** My total spending is *lower* during exam periods than in regular weeks. |
| **RQ2** | Does what I spend money on change? | **H2:** Food and coffee take a *larger share* of my spending during exam periods. |
| **RQ3** | What happens after an exam? | **H3:** My spending is *higher* in the days right after an exam ("reward spending"). |
| **RQ4** | Do I text less during exam periods? | **H4:** I send *fewer* messages per day during exam periods. |
| **RQ5** | Do I text later at night during exam periods? | **H5:** A *larger share* of my messages is sent late at night (00:00–05:00) during exam periods. |

H1–H3 were written on 16 December 2026, before the bank data was read. H4 and H5 were added on 22 December 2026, after the spending results but **before the WhatsApp chats were exported** (see the commit history of this file).

## Results

### Hypothesis tests (`notebooks/03_hypothesis_tests.ipynb`)

| | Exam / post-exam periods | Regular weeks | Difference (95% CI) | Welch t-test | Mann-Whitney U | Verdict |
|---|---|---|---|---|---|---|
| **H1** Total spending (1 = a regular day) | 1.08 | 1.01 | +0.07 (−0.11 to +0.27) | p = 0.454 | p = 0.898 | not supported |
| **H2** Share spent on food & coffee | 58.4% | 59.5% | −1.0 pts (−10.7 to +8.5) | p = 0.840 | p = 0.913 | not supported |
| **H3** Total spending after exams | 1.18 | 1.01 | +0.17 (−0.13 to +0.50) | p = 0.304 | p = 0.605 | not supported |

![Each exam period, post-exam period and regular week](figures/hypothesis_units.png)

**What this means**
- **H1:** I do not spend less during exam periods; if anything, slightly more. The confidence interval makes a drop of more than about 10% unlikely.
- **H2:** What I spend my money on does not change either. The small difference seen in the first exploratory charts disappeared once whole periods were compared.
- **H3:** After exams I spent 18% more on average, in the predicted direction, but the interval is wide and includes no difference at all. This is at most a weak hint.

**Robustness checks.** The verdicts are the same (not supported for all three hypotheses) with a **7-day** exam window, **without school card top-ups** and **without finals weeks**.

### What happens on an exam day? *(exploratory, `notebooks/04_exam_days.ipynb`)*

These questions were asked *after* the main tests, so the results are leads for future questions, not confirmed findings.

| | Days | Spending (1 = a regular day) | Purchases per day | Late-night purchases per day |
|---|---|---|---|---|
| Regular days | 511 | 1.00 | 4.55 | 0.24 |
| Day before an exam | 43 | 0.92 | 4.53 | 0.26 |
| Exam days | 50 | 1.17 | 4.78 | 0.24 |

None of these differences is significant (Mann-Whitney U, all p > 0.2).

![When during the day I spend](figures/exam_day_time_of_day.png)

The **time of day** is different (chi-square test, p = 0.019, debit card only):
- On exam days, **18.6%** of purchases happen in the morning (05–11), compared with **7.9%** on regular days.
- Fewer purchases happen at midday (11–15): **15.7%** compared with **27.8%**.
- On the day before an exam, a larger share happens late in the evening (22–24), but this is because I buy less during the day, not more at night: the number of late-night purchases is the same.
- Morning purchases on exam days are *less* often food & coffee than on regular mornings, so "a coffee before the exam" is not what drives the pattern.

This was the only significant result out of seven exploratory tests, and some cells of the chi-square table are small, so it may be due to chance.

### Messaging rhythm (`notebooks/05_whatsapp_rhythm.ipynb`)

| | Exam periods | Regular weeks | Difference (95% CI) | Welch t-test | Mann-Whitney U | Verdict |
|---|---|---|---|---|---|---|
| **H4** Messages per day (1 = a regular day) | 1.07 | 1.02 | +0.05 (−0.37 to +0.51) | p = 0.846 | p = 0.614 | not supported |
| **H5** Share of messages sent 00:00–05:00 | 8.3% | 7.6% | +0.7 pts (−3.2 to +4.8) | p = 0.754 | p = 0.592 | not supported |

- **H4:** I do not text less during exam periods. Message counts vary a lot from day to day, so the interval is wide: a moderate change cannot be ruled out.
- **H5:** The share of late-night messages is almost the same. The interval is narrow, so a large shift to the night is unlikely.
- The verdicts are the same with a **7-day** exam window and **without finals weeks**.

![When during the day I send messages](figures/messages_by_hour.png)

*Exploratory:* the daily rhythm looks very similar on all three kinds of days. On exam days, more messages are sent just after midnight (about 9.5% between 00:00 and 01:00, compared with 5.5% on regular days) and fewer in the late morning, when the exam usually takes place. These hourly differences were not tested and single hours are noisy.

## Data

| Source | What it contains | Period |
|---|---|---|
| Akbank debit card | Every card purchase with date, time and merchant (yearly account statements, PDF) | 2023 – 2026 |
| Akbank credit card | My supplementary card's purchases (monthly statements, PDF) | 2023 – 2026 |
| WhatsApp (iPhone export) | The time of every message I sent in 6 chats (message text is never kept) | 2022 – 2026 |
| `data/exam_dates.xlsx` | My midterm dates, course by course (from my transcript and course pages) | 2023 – 2026 |
| `data/academic_calendar.csv` | Start of classes, last class day and finals weeks of each term ([Sabancı University academic calendar](https://www.sabanciuniv.edu/en/academic-calendar)) | 2023 – 2026 |
| `data/holidays.csv` | Public holidays and spring breaks | 2023 – 2027 |

### Cleaning decisions

- **Only real spending is counted.** Bank transfers, money sent to friends, allowance, credit card bill payments and bank fees are excluded.
- **Refunds** are subtracted. **Installment purchases** are counted once, on the purchase date, at full price.
- **Shared credit card.** The credit card is shared with a family member. Only the section of my supplementary card is used, plus a few merchants on campus that I checked by hand.
- **Tuition** (payments of 20,000 TL or more) is removed, because it is not everyday spending behaviour.
- **School card top-ups** (money loaded onto my university card) are counted as food & coffee, because the card is used almost only at campus cafés and cafeterias. Their date is the top-up date, not the day the money was spent.
- **Food & coffee** is identified from merchant names (cafés, restaurants, food delivery, vending machines, campus food).
- **WhatsApp chats start at different times** (between September 2022 and March 2025). In each term, only the chats that already existed when classes started are counted, so a new chat cannot make my messaging look higher.

## Privacy

Bank statements contain personal and financial information about me and others, so **no raw data is in this repository**.

- `data/raw/` (PDF statements) and `data/interim/` (single transactions) are excluded with `.gitignore`.
- Notebook outputs show only counts, totals, shares and charts, never merchant names or single payments.
- The only spending data shared is `data/processed/daily_spending.csv`: one row per day with daily totals and period labels.
- WhatsApp exports stay in `data/raw/whatsapp/`. While reading them, message text and other people's messages are dropped immediately; chats are called `chat_1` … `chat_6`. Only daily message counts are shared (`data/processed/daily_messages.csv`).

## Method

**1. Read the PDFs** (`01_pdf_to_csv.ipynb`)
The statements are parsed into tables. Every debit card row is checked against the running account balance (no mismatches), and the credit card statements are checked for missing months (none).

**2. Label every day** (`02_label_days_and_eda.ipynb`, rules in `day_labels.py`)

| Label | Definition |
|---|---|
| `exam` | The 3 days before a midterm and the midterm day; the finals week of each term |
| `post_exam` | The 3 days after an exam period ends (during the term) |
| `regular` | Other days of a fall or spring term |
| `holiday`, `break` | Public holidays, spring break, summer and winter break (not compared) |

*How the window was chosen.* A first exploratory look used a 7-day window and added the 7 days before each finals week. With it, almost half of all term days counted as exam period, and the finals block was a three-week guess. Before any hypothesis test, the window was set to 3 days (when I actually study most) and the finals week was used on its own. The 7-day window is reported as a robustness check.

**3. Correct for inflation and allowance changes**
Prices in Turkey rose sharply between 2023 and 2026. Each day is divided by the average regular day of the same term:

`relative spending = daily total / mean daily total on regular days of that term`

A value of 1.2 means "20% more than a normal day that term".

**4. Test the hypotheses** (`03_hypothesis_tests.ipynb`)
Days within the same exam period are not independent, so the units compared are **periods**, not days: each exam period, each post-exam period and each regular week (at least 4 regular days) is one observation. Each hypothesis is tested with a **Welch t-test** and a **Mann-Whitney U test** (two-sided, α = 0.05), with a 95% bootstrap confidence interval for the difference. A hypothesis counts as supported only if both tests are significant and the difference goes in the predicted direction.

**5. Explore exam days** (`04_exam_days.ipynb`)
Single exam days, the days before them and regular days are compared with Mann-Whitney U tests, and the time-of-day distribution of debit card purchases with a chi-square test.

**6. Messaging rhythm** (`05_whatsapp_rhythm.ipynb`)
The same day labels, units and tests as in step 4, applied to the number of messages I sent per day (relative to a regular day of the same term) and to the share sent between 00:00 and 05:00.

## Limitations

- **One person.** The results describe my own behaviour and cannot be generalised.
- **Correlation, not causation.** Exam periods also differ in other ways (time of the term, weather, social events, day of the week).
- **Few units.** There are only a few dozen exam periods, so small effects cannot be detected. "Not supported" means no clear difference was found, not that there is certainly none.
- **Exam calendar as a proxy for stress.** I did not measure stress directly.
- **Card spending only.** Cash payments and payments made by friends on my behalf are missing.
- **Finals dates.** Most final exam dates are unknown, so the whole finals week is used.
- **Time of day** is only available for debit card purchases.
- **Only six chats.** Messages in other chats and other apps are not counted, and in 2023 only one chat is available, so those terms carry little information.
- **Inflation within a term.** Prices also rise within a term, so days late in the term (including finals) may look slightly more expensive.

## Repository structure

```
data/
  exam_dates.xlsx            my midterm dates
  academic_calendar.csv      term and finals dates
  holidays.csv               public holidays and breaks
  processed/
    daily_spending.csv       one row per day (shared)
    daily_messages.csv       daily message counts (shared)
  raw/, interim/             personal data (not in the repository)
figures/                     charts produced by the notebooks
notebooks/
  01_pdf_to_csv.ipynb        PDF statements -> transaction tables
  statement_parser.py        PDF reading helpers
  02_label_days_and_eda.ipynb  day labels and first charts
  day_labels.py              rules for labelling days (used by 02 and 03)
  03_hypothesis_tests.ipynb  H1-H3 with robustness checks
  04_exam_days.ipynb         exploratory look at exam days
  05_whatsapp_rhythm.ipynb   H4-H5: messaging rhythm
```

## How to reproduce

- **Notebook 03** runs on the files in this repository only: install `pandas`, `scipy`, `matplotlib` and `openpyxl`, then run it.
- **Notebooks 01, 02 and 04** need the raw bank statements, which are private. With your own Akbank PDF statements in `data/raw/debit_card/` and `data/raw/credit_card/`, run 01, 02 and 04 in order (also needs `pymupdf`).
- **Notebook 05** needs WhatsApp chat exports (iPhone, "Export Chat → Without Media") in `data/raw/whatsapp/`. Set `MY_NAME` to your name as it appears in the export.
