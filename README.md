# Receipts and Read Receipts: My Exam Seasons

**How do exams change my spending and my messaging?**
DSA210 Introduction to Data Science · Sabancı University · Fall 2026

**Slides:** [presentation.pdf](presentation.pdf)

---

## Summary

I expected exams to change how much I spend, what I spend it on, and how much and how late I text. Four years of my own bank statements and WhatsApp messages say they don't: **none of my five hypotheses was supported**, and every result held in the robustness checks. What exams seem to change is the **rhythm of the day**: on exam days I start spending earlier and skip the usual lunchtime purchases, and I send more messages around midnight before a midterm. The clearest pattern is in **finals**: during finals I send about a third fewer messages, and almost twice as large a share of them after 22:00. These are exploratory findings (only seven finals periods), not confirmed results.

## Motivation

Exams change how I sleep, eat and spend my days. This project asks whether they also change how I spend my money and how I communicate. I use four years of my own bank transactions, my own WhatsApp messages and my own exam calendar to compare the weeks with exams with the weeks without.

## Research questions and hypotheses

| | Research question | Hypothesis |
|---|---|---|
| **RQ1** | Do I spend more or less during exam periods? | **H1:** My total spending is *lower* during exam periods than in regular weeks. |
| **RQ2** | Does what I spend money on change? | **H2:** Food and coffee take a *larger share* of my spending during exam periods. |
| **RQ3** | What happens after an exam? | **H3:** My spending is *higher* in the days right after an exam ("reward spending"). |
| **RQ4** | Do I text less during exam periods? | **H4:** I send *fewer* messages per day during exam periods. |
| **RQ5** | Do I text later at night during exam periods? | **H5:** A *larger share* of my messages is sent late at night (22:00–03:00) during exam periods. |

H1–H3 were written on 16 December 2026, before the bank data was read. H4 and H5 were added on 22 December 2026, after the spending results but before the WhatsApp chats were exported (see the commit history of this file). *Night in H5 was first defined as 00:00–05:00; I changed it to 22:00–03:00 after seeing the hour profile, because 03:00–05:00 is almost always empty and 22:00–00:00 is when I am usually still up.*

## Results

### Spending (`notebooks/03_hypothesis_tests.ipynb`)

Exam periods = weeks with at least one midterm and finals periods (38 units); regular weeks = weeks without a midterm (79 units). Spending is relative to a day in a quiet week of the same term (1 = a quiet week).

| | Exam periods | Regular weeks | Difference (95% CI) | Welch t-test | Mann-Whitney U | Verdict |
|---|---|---|---|---|---|---|
| **H1** Spending per day | 1.06 | 1.00 | +0.06 (−0.08 to +0.20) | p = 0.427 | p = 0.756 | not supported |
| **H2** Share spent on food & coffee | 62.4% | 62.1% | +0.3 pts (−7.7 to +8.3) | p = 0.940 | p = 0.877 | not supported |
| **H3** Spending in the week right after an exam week* | 0.95 | 1.01 | −0.06 (−0.21 to +0.10) | p = 0.481 | p = 0.407 | not supported |

\* compared with the other midterm-free weeks (17 vs. 62 weeks).

![Every week of every term by number of midterms](figures/hypothesis_units.png)

**What this means**
- **H1:** I do not spend less during exam periods; if anything, slightly more. The interval makes a drop of more than about 8% unlikely.
- **H2:** The share I spend on food and coffee is almost exactly the same (about 62% in both groups). The narrow interval rules out a large shift.
- **H3:** There is no "reward spending" in the week after an exam; spending is, if anything, slightly lower.
- **Does the number of exams matter?** No: the Spearman correlation between the number of exams in a unit and spending is ρ = +0.05 (p = 0.61), and with the food & coffee share ρ = +0.04 (p = 0.66).
- **Robustness checks:** the verdicts are the same without finals, with busy weeks only (2+ midterms and finals), and without school card top-ups.

### Messaging (`notebooks/05_whatsapp_rhythm.ipynb`)

| | Exam periods | Regular weeks | Difference (95% CI) | Welch t-test | Mann-Whitney U | Verdict |
|---|---|---|---|---|---|---|
| **H4** Messages per day (1 = a quiet week) | 1.03 | 0.99 | +0.04 (−0.31 to +0.46) | p = 0.839 | p = 0.742 | not supported |
| **H5** Share of messages sent 22:00–03:00 | 22.6% | 20.1% | +2.6 pts (−4.5 to +9.6) | p = 0.483 | p = 0.742 | not supported |

- **H4:** I do not text less during exam periods overall. Message counts vary a lot from week to week, so the interval is wide.
- **H5:** The late-night share is only slightly higher, and the difference could easily be chance.
- The number of exams does not matter either (Spearman ρ = −0.05 and +0.08), and the verdicts are the same without finals and with busy weeks only.

### Exploratory findings

These were not part of the hypotheses and were looked at after the main tests, so they are **leads, not confirmed results**.

**1. Finals change my messaging, midterms don't.**

| | Messages per day (1 = a quiet week) | Share sent 22:00–03:00 |
|---|---|---|
| No midterm | 0.99 | 20.1% |
| 1 midterm | 1.22 | 16.3% |
| 2+ midterms | 0.99 | 22.4% |
| **Finals** | **0.68** | **38.6%** |

During finals I send about a third fewer messages, and almost twice as large a share of them at night, exactly what H4 and H5 predicted. Because exam periods are mostly midterm weeks, this disappears in the main test (without finals, the night share of exam periods drops to 19.1%). There are only seven finals periods, so this needs more data before it can be called a finding.

**2. Exam days change the rhythm of my day** (`notebooks/04_exam_days.ipynb`, debit card purchases with a time stamp).

![When during the day I spend](figures/exam_day_time_of_day.png)

- On midterm days, **17.4%** of purchases happen in the morning (05–11), compared with **7.3%** on days in midterm-free weeks, and fewer at midday (11–15): **15.9%** compared with **27.8%** (chi-square test, p = 0.021; some expected counts are small, so the p-value is approximate).
- **91%** of midterm-day purchases at midday are food & coffee (66% on other days): probably lunch after the exam.
- On the day before a midterm, twice as large a share of purchases happens late in the evening (22–24): 20.4% compared with 10.5%.
- Daily totals do not differ: spending on midterm days is 1.22 and on the day before 0.94 (Mann-Whitney, p = 0.37 and p = 0.69). Only one of the seven exploratory tests in this notebook was significant.

![When during the day I send messages](figures/messages_by_hour.png)

- On midterm days, about **9.5%** of my messages are sent between 00:00 and 01:00, compared with about 5.5% on days in midterm-free weeks, and fewer in the late morning, when the exam usually takes place.

**3. Where the money goes.**

![Spending by category and number of midterms](figures/categories_by_exam_group.png)

Spending per day by category (1 = a quiet week of the same term):

| | No midterm | 1 midterm | 2+ midterms | Finals |
|---|---|---|---|---|
| Food | 1.00 | 0.99 | 1.00 | 1.31 |
| Coffee | 1.01 | 0.79 | 0.99 | 1.36 |
| Market | 0.98 | 0.61 | 0.39 | 0.44 |
| Transport | 1.01 | 0.80 | 1.49 | 1.28 |
| Shopping | 0.98 | 1.18 | 1.40 | 0.10 |
| Fun & travel | 0.98 | 1.52 | 0.65 | 2.52 |
| Other | 1.00 | 0.93 | 0.78 | 1.16 |

- **Supermarket spending drops in exam weeks** (to about 40% of a quiet week with 2+ midterms or finals; Mann-Whitney p = 0.13): I probably cook less and eat on campus.
- **During finals**, food (1.31) and coffee (1.36) go up and shopping almost stops (0.10). This fits the idea behind H2, but it rests on seven finals periods.
- Fun & travel is high during finals (2.52), most likely tickets for the break bought at the end of the term rather than "exam stress".
- None of the category differences is significant (seven comparisons; Bonferroni cut-off 0.007).

## Data

| Source | What it contains | Period used |
|---|---|---|
| Akbank debit card | Every card purchase with date, time and merchant (yearly account statements, PDF) | Spring 2023 – 5 Dec 2026 |
| Akbank credit card | My supplementary card's purchases (monthly statements, PDF) | Spring 2023 – 5 Dec 2026 |
| WhatsApp (iPhone export) | The time of every message I sent in 6 chats, 161,393 messages (message text is never kept) | Spring 2023 – Dec 2026 |
| `data/exam_dates.xlsx` | My midterm dates, course by course (57 dates, from my transcript and course pages) | 2023 – 2026 |
| `data/academic_calendar.csv` | Start of classes, last class day and finals of each term ([Sabancı University academic calendar](https://www.sabanciuniv.edu/en/academic-calendar)) | 2023 – 2027 |

Eight terms are used: Spring 2023 to Fall 2026 (Fall 2026 until 5 December, before its finals). Summer terms are left out because they have no exam dates.

![What I spend on during the terms](figures/category_shares.png)

### Cleaning decisions

- **Only real spending is counted.** Bank transfers, money sent to friends, allowance, credit card bill payments, interest and card fees are excluded.
- **Bank discounts and cashback** are not counted, so every purchase counts at its full price. **Refunds** of a specific purchase are subtracted. **Installment purchases** are counted once, on the purchase date, at full price.
- **Purchases abroad** are converted to TL using the TL amount on the statement, not the original currency.
- **Shared credit card.** The credit card is shared with a family member. Only the section of my supplementary card is used, plus a few merchants on campus that I checked by hand.
- **Tuition** (single payments of 20,000 TL or more) is removed, because it is not everyday spending behaviour.
- **Categories** (food, coffee, market, transport, shopping, fun & travel, other) come from keywords in the merchant names, decided merchant by merchant (`notebooks/categories.py`). School card top-ups count as food, because the card is used almost only at campus cafés and cafeterias; their date is the top-up date, not the day the money was spent.
- **The two cards' statements end on different days**, so data is used only until the earlier end date.
- **WhatsApp chats start at different times** (between September 2022 and March 2025). In each term, only the chats that already existed when classes started are counted, so a new chat cannot make my messaging look higher.

## Method

**1. Read the PDFs** (`01_pdf_to_csv.ipynb`, helpers in `statement_parser.py`)
The statements are parsed into tables. Every debit card row is checked against the running account balance (no mismatches), and the credit card statements are checked for missing months (none).

**2. Categories and exam weeks** (`02_label_days_and_eda.ipynb`, rules in `categories.py` and `day_labels.py`)

| | Definition |
|---|---|
| **Unit** | Every calendar week (Monday–Sunday) of a term. The **finals period** of a term is one unit, because it spreads over two or three calendar weeks. Public holidays stay in; cut-off weeks with fewer than 4 days are dropped. |
| **Number of exams** | Midterms in that week. A finals period counts as 6, because I usually had about six finals within ten days. |
| **Exam period** | A week with 1 or more midterms, or a finals period (15 + 16 + 7 = 38 units). |
| **Regular week** | A week with no midterm (79 units). |
| **Week right after an exam** | A midterm-free week right after a week with at least one midterm (17 weeks). The days after the finals fall in the break, so they cannot be used. |

*Why weeks?* My first version labelled single days as "exam period" (the 3 days before a midterm). That definition was too coarse: close midterms merged into long blocks, and almost half of each term ended up as exam or post-exam days. Weekly units with an exam count replaced it; the first version also found no effects.

**3. Correct for inflation and allowance changes**
Prices in Turkey rose sharply between 2023 and 2026. Each day is divided by the mean day of the midterm-free weeks of the same term:

`relative spending = daily spending / mean daily spending in the midterm-free weeks of that term`

A value of 1.2 means "20% more than a day in a quiet week of that term".

**4. Test the hypotheses** (`03_hypothesis_tests.ipynb` for H1–H3, `05_whatsapp_rhythm.ipynb` for H4–H5)
Days within the same week are not independent, so the units compared are weeks. Exam periods are compared with regular weeks using a **Welch t-test** and a **Mann-Whitney U test** (two-sided, α = 0.05), with a 95% bootstrap confidence interval for the difference. A hypothesis counts as supported only if both tests are significant and the difference goes in the predicted direction. As an additional analysis, the **Spearman rank correlation** between the number of exams and the measure asks whether more exams mean a bigger change.

**5. Robustness checks**
The same tests without finals, with busy weeks only (weeks with a single midterm left out) and, for spending, without school card top-ups.

**6. Exploration** (`04_exam_days.ipynb` and the last sections of 03 and 05)
Midterm days, the days before them and days in midterm-free weeks are compared with Mann-Whitney U tests; the time of day of debit card purchases with a chi-square test; categories and message hours descriptively.

## Limitations

- **One person.** The results describe my own behaviour and cannot be generalised.
- **Correlation, not causation.** Exam weeks also differ in other ways (time of the term, weather, social events).
- **Few units.** There are 38 exam units and only 7 finals periods, so small effects cannot be detected. "Not supported" means no clear difference was found, not that there is certainly none.
- **Exam calendar as a proxy for stress.** I did not measure stress directly.
- **Card spending only.** Cash payments and payments made by friends on my behalf are missing.
- **Time of day** is only available for debit card purchases.
- **Only six chats.** Messages in other chats and other apps are not counted, and in 2023 only one chat is available, so those terms carry little information.
- **Categories from merchant names.** A few merchants could not be identified and are counted as "other".

## Privacy

Bank statements and chats contain personal information about me and others, so **no raw data is in this repository**.

- `data/raw/` (PDF statements, chat exports) and `data/interim/` (single transactions) are excluded with `.gitignore`.
- Notebook outputs show only counts, shares, relative values and charts, never merchant names or single payments.
- The only spending data shared is `data/processed/daily_spending.csv`: one row per day with daily totals per category and the exam-week labels.
- While reading the chats, message text and other people's messages are dropped immediately; chats are called `chat_1` … `chat_6`. Only daily message counts are shared (`data/processed/daily_messages.csv`).

## Repository structure

```
data/
  exam_dates.xlsx              my midterm dates
  academic_calendar.csv        term and finals dates
  processed/
    daily_spending.csv         one row per day, totals per category (shared)
    daily_messages.csv         daily message counts (shared)
  raw/, interim/               personal data (not in the repository)
figures/                       charts produced by the notebooks
presentation.pdf               project slides (11 pages)
notebooks/
  01_pdf_to_csv.ipynb          PDF statements -> transaction tables
  statement_parser.py          PDF reading helpers
  02_label_days_and_eda.ipynb  categories, exam weeks, first charts
  categories.py                spending category rules
  day_labels.py                exam-week rules (used by 02-05)
  03_hypothesis_tests.ipynb    H1-H3, robustness checks, categories
  04_exam_days.ipynb           exploratory look at exam days
  05_whatsapp_rhythm.ipynb     H4-H5: messaging rhythm
```

## How to reproduce

- **Notebook 03** runs on the files in this repository only: install `pandas`, `scipy`, `matplotlib` and `openpyxl`, then run it.
- **Notebooks 01, 02 and 04** need the raw bank statements, which are private. With your own Akbank PDF statements in `data/raw/debit_card/` and `data/raw/credit_card/`, run 01, 02 and 04 in order (also needs `pymupdf`).
- **Notebook 05** needs WhatsApp chat exports (iPhone, "Export Chat → Without Media") in `data/raw/whatsapp/`. Set `MY_NAME` to your name as it appears in the export.
