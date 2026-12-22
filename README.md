# Exam Season on My Bank Statement

**How does my spending change around exams?**
DSA210 Introduction to Data Science · Sabancı University · Fall 2026

---

## Motivation

Exams change how I sleep, eat and spend my days. This project asks whether they also change how I spend my money.
I use four years of my own bank transactions and my own exam calendar to compare spending in the days before exams, right after exams and during regular weeks of the term.

## Research questions and hypotheses

The hypotheses below were written **before** I looked at the data.

| | Research question | Hypothesis |
|---|---|---|
| **RQ1** | Do I spend more or less during exam periods? | **H1:** My total daily spending is *lower* during exam periods than on regular days. |
| **RQ2** | Does what I spend money on change? | **H2:** Food and coffee take a *larger share* of my spending during exam periods. |
| **RQ3** | What happens after an exam? | **H3:** My spending is *higher* in the days right after an exam ("reward spending"). |

## Data

| Source | What it contains | Period |
|---|---|---|
| Akbank debit card | Every card purchase with date, time and merchant (yearly account statements, PDF) | 2023 – 2026 |
| Akbank credit card | My supplementary card's purchases (monthly statements, PDF) | 2023 – 2026 |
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

## Privacy

Bank statements contain personal and financial information about me and others, so **no raw data is in this repository**.

- `data/raw/` (PDF statements) and `data/interim/` (single transactions) are excluded with `.gitignore`.
- Notebook outputs show only counts, totals and charts, never merchant names or single payments.
- The only data file shared is `data/processed/daily_spending.csv`: one row per day with daily totals and period labels.

## Method

**1. Read the PDFs** (`notebooks/01_pdf_to_csv.ipynb`)
The statements are parsed into tables. Every debit card row is checked against the running account balance, and every month of credit card statements is checked for gaps.

**2. Label every day** (`notebooks/02_label_days_and_eda.ipynb`)

| Label | Definition |
|---|---|
| `exam` | The 7 days before a midterm and the midterm day, and the finals week of each term |
| `post_exam` | The 3 days after an exam period ends |
| `regular` | Other days of a fall or spring term |
| `holiday`, `break` | Public holidays, spring break, summer and winter break (not compared) |

**3. Correct for inflation and allowance changes**
Prices in Turkey rose sharply between 2023 and 2026. Instead of comparing raw amounts across years, each day is divided by the average regular day of the same term:

`relative spending = daily total / mean daily total on regular days of that term`

A value of 1.2 means "20% more than a normal day that term".

**4. Test the hypotheses** *(in progress)*
Days within the same exam period are not independent, so the tests will compare exam periods as units, and repeat the analysis with weekly totals, without school card top-ups and with a shorter (3-day) exam window.

## First look *(preliminary)*

![Weekly spending with exam periods shaded](figures/weekly_spending.png)

![Spending relative to a regular day](figures/period_comparison.png)

| | Regular days | Exam periods | Post-exam days |
|---|---|---|---|
| Days | 401 | 388 | 51 |
| All spending (relative) | 1.00 | 1.05 | 1.29 |
| Food & coffee (relative) | 1.00 | 1.12 | 1.04 |
| Food & coffee share of spending | 57% | 60% | 50% |

What the first charts suggest, before formal testing:
- **H1 is not supported so far:** I do not spend less during exam periods. Total spending stays about the same.
- **H2 points in the expected direction:** more of my money goes to food and coffee during exam periods.
- **H3 is possible but uncertain:** spending is higher after exams, but this rests on only 51 days, and the extra spending is not on food.

The intervals in the chart treat days as independent and are therefore too narrow. The formal tests will decide.

## Repository structure

```
data/
  exam_dates.xlsx          my midterm dates
  academic_calendar.csv    term and finals dates
  holidays.csv             public holidays and breaks
  processed/
    daily_spending.csv     one row per day (shared)
  raw/, interim/           personal data (not in the repository)
figures/                   charts produced by the notebooks
notebooks/
  01_pdf_to_csv.ipynb      PDF statements -> transaction tables
  statement_parser.py      PDF reading helpers
  02_label_days_and_eda.ipynb  day labels and first charts
```

## How to reproduce

1. Install Python with `pandas`, `matplotlib`, `openpyxl` and `pymupdf`.
2. Put your own Akbank PDF statements into `data/raw/debit_card/` and `data/raw/credit_card/`.
3. Run `notebooks/01_pdf_to_csv.ipynb`, then `notebooks/02_label_days_and_eda.ipynb`.

Without the raw statements, notebook 02 and later analyses can be followed from `data/processed/daily_spending.csv`.

## Limitations

- **One person.** The results describe my own behaviour and cannot be generalised.
- **Correlation, not causation.** Exam periods also differ in other ways (time of the term, weather, social events).
- **Exam calendar as a proxy for stress.** I did not measure stress directly.
- **Card spending only.** Cash payments and payments made by friends on my behalf are missing.
- **Finals dates.** Most final exam dates are unknown, so the whole finals week is used.
- **Inflation within a term.** Prices also rise within a term, so days late in the term (including finals) may look slightly more expensive.

## Project status

- [x] Research question and hypotheses
- [x] Data collection (bank statements, exam dates, academic calendar)
- [x] Data cleaning and privacy checks
- [x] Day labelling and exploratory analysis
- [ ] Hypothesis testing
- [ ] Exam-day analysis (what I buy on the day of an exam)
- [ ] Final report and presentation
