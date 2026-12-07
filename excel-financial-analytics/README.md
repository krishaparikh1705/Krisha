# Excel Financial Analytics Challenge — AI Job Market, NVIDIA & Bond Pricing

**Completed in Excel, using Excel.** The finished workbook is
`Krisha_Financial_Analytics_Challenge_Completed.xlsx` in this folder,
built from the blank challenge template with real Excel formulas:
`Job Market Analyze` uses Data Validation dropdowns with AVERAGEIFS and
INDEX/MATCH lookups against the dataset and the reference sheet; three
real pivot tables and pivot charts cover average years of experience by
job title, count of postings by job title, and sum of salary by job
title and experience level; the `Dashboards` sheet holds the charts;
NVIDIA daily returns use structured table references with AVERAGE,
STDEV.S, VAR.S, MIN, MAX and COUNT summary statistics and a portfolio
scenario table for weights 10% to 100%; the bond model uses a
semi-annual coupon frequency (assumed and labelled, the template left
it blank), cash-flow schedule formulas, and a 2-input Data Table for
bond price sensitivity (coupon rate x YTM). A true Excel slicer could
not be created by the tooling used to build the file, so Data
Validation dropdowns drive the lookups instead — a slicer can be
inserted in Excel (Insert > Slicer) if required. The Data Table is a
real Excel Data Table; it calculates when the file is opened in Excel.

**Honest note:** this completed workbook is my Excel work, and I am
not claiming a pass or a badge here — the graded TMU TRSM challenge
submission is separate and this file was not submitted for it. The
Python files in this folder (`analysis.py`, `charts.py`, `results/`,
and the matplotlib charts in `charts/`) are Muse's earlier portfolio
reproduction and verification of the same analysis, added before the
Excel workbook was completed. They are NOT the Excel work itself and
were kept only so the numbers could be checked against the workbook.

The challenge has three parts: an AI job market salary analysis, an
NVIDIA stock analysis, and a bond pricing and duration model. The Excel
techniques the challenge teaches (XLOOKUP, AVERAGEIFS, Data Validation,
PivotTables and Pivot Charts, Slicers, What-If Analysis with Data
Tables) are the methods this workbook follows.

## The datasets

- **AI Job Market Trends 2026** — 10,345 postings, 6 job titles (AI Engineer,
  Machine Learning Engineer, Business Analyst, Data Scientist, Data Engineer,
  Data Analyst) and 3 experience levels (Entry, Mid, Senior). Columns include
  salary, years of experience, company size and industry, remote type,
  education level, skill flags (Python, SQL, ML, deep learning, cloud),
  hiring urgency and job openings. No missing values.
- **NVIDIA Corporation** — 5,996 trading days, 22 January 1999 to
  16 November 2022. Date, High, Low, Open, Close, Volume and Adj Close.
  The Daily Return column was blank in the template; I calculated it.
  The template's Portfolio Scenario Table also gives a Risk-Free Rate of
  4.5% (cell K15) and a Market Return (Rm) of 10% (cell K25), which the
  portfolio scenarios use.
- **Cash Flow (bond model)** — inputs pre-filled in the template: face value
  $1,000, coupon rate 5%, yield to maturity 6%, 10 years to maturity.
  Coupon frequency was left blank in the template (see the assumption below).

## What I found

### A. AI Job Market

- **Average salary overall: $113,438** (median $113,082), ranging from
  $45,083 to $204,143. Total salary across all postings: $1,173,518,461.
- **AI and ML engineers earn far more than the other four roles.**
  AI Engineer averages $139,945 and Machine Learning Engineer $139,705,
  while Business Analyst ($101,642), Data Engineer ($99,711), Data Scientist
  ($99,646) and Data Analyst ($99,136) all sit near $100,000.
- **The level premium is steepest at the top.** Entry averages about
  $75,000 for the four non-engineering roles but about $115,600–$115,900
  for AI and ML engineers. Senior AI Engineer averages $164,808 and Senior
  ML Engineer $165,379, against about $125,000 for Senior Business Analyst,
  Data Analyst, Data Engineer and Data Scientist.
- **Postings are spread almost evenly:** Business Analyst 1,773, AI Engineer
  1,742, ML Engineer 1,740, Data Analyst 1,711, Data Scientist 1,703,
  Data Engineer 1,676.
- **Average years of experience is almost flat by title** (6.81 to 7.06
  years), and it barely differs by level either — Entry averages 6.95 years,
  Mid 6.90, Senior 7.00. Years of experience is effectively unrelated to
  role or level in this dataset (see the quirks below).
- **The "True Average Salary per Role" reference sheet does not match the
  dataset.** In 13 of the 18 role-by-level cells the reference average is
  higher than the dataset average. The biggest gaps where the reference is
  higher: Business Analyst Senior (reference $185,000 vs dataset $125,521,
  32.15% below), Business Analyst Mid ($142,000 vs $101,263, 28.69% below)
  and Data Scientist Senior ($175,000 vs $124,926, 28.61% below). By
  absolute gap, the largest are Data Engineer Entry (dataset 34.10% above
  the reference) and Data Analyst Entry (29.85% above). The closest matches
  are AI Engineer Entry ($115,000 vs $115,899, 0.78% above) and AI Engineer
  Senior ($170,000 vs $164,808, 3.05% below). The reference values look like
  external benchmarks, not the dataset's own averages — so I reported the
  comparison rather than treating the reference sheet as the answer.
- **Against the overall median salary of $113,082:** every Entry average is
  under the median except AI and ML Engineer Entry; every Senior average is
  over it; Mid is over only for AI and ML Engineer.

### B. NVIDIA

- **5,996 trading days, 5,995 daily returns**, calculated from Adj Close
  (split-adjusted). Mean daily return 0.1735%, standard deviation 3.8244%
  (STDEV.S), variance 0.1463% (VAR.S).
- **Annualised mean return 43.73%** (mean daily return x 252 trading days);
  annualised volatility 60.71% (daily standard deviation x the square root
  of 252). The compound annual growth rate from the first to the last
  Adj Close ($0.38 to $159.10) is 28.93% using a 252-trading-day exponent
  (the calendar CAGR over the actual 22 Jan 1999 to 16 Nov 2022 span is
  28.90%) — lower than the 43.73% arithmetic annualised mean, which is
  expected: the arithmetic mean is pulled up by the very large early moves.
- **Worst day: -35.23% on 6 August 2004. Best day: +42.41% on 7 March 2000.**
  Both are real price moves in the raw data (Close fell and rose with
  Adj Close), not split-adjustment artefacts.
- **Wild years (calendar-year returns, last close of the year vs last close
  of the previous year):** 2001 up 308.35%, 2002 down 82.80%, 2016 up
  226.96%, 2021 up 125.48%, 2022 down 45.87% (to 16 November). 1999 is a
  partial year — the data starts on 22 January — so it has no calendar-year
  return.
- **Portfolio scenarios** (expected return = (1 - NVDA weight) x the 4.5%
  risk-free rate + NVDA weight x the annualised mean NVDA return; the 4.5%
  is the template's own Risk-Free Rate, NVIDIA sheet cell K15, and the
  template also gives a Market Return of 10% in K25): 10% weight gives
  8.42%, 50% gives 24.12%, 100% gives 43.73%. The template's own scenario
  weights are 10/25/50/75/100; the table here uses 10% steps. The
  CAGR-based figures are shown alongside as a cross-check (10% gives
  2.89%, 100% gives 28.93%). Volatility scales with the weight too:
  6.07% at a 10% weight, 60.71% at 100%.

### C. Bond Pricing & Duration

- **Assumption: coupon frequency is SEMI-ANNUAL (2 payments a year).** The
  template left it blank; semi-annual is the market standard and is labelled
  everywhere it matters.
- **Coupon payment $25.00 per period, 20 periods, periodic YTM 3.00%.**
- **Bond price $925.61 (92.56% of face value).** The coupon (5%) is below
  the yield (6%), so the bond trades at a discount. I verified the price two
  ways: summing the present value of all 20 cash flows, and the closed-form
  annuity plus discounted principal — both give $925.61 exactly.
- **Accrued interest $13.70**, using the template's own formula
  (coupon payment x frequency / 365 x days since the current date, with the
  template's current date set to 100 days ago). Note the template's formula
  uses coupon frequency where a days-in-period count would normally sit —
  I followed the template and flagged it rather than rewriting it.
- **Total interest over the life of the bond $500.00** (20 coupon payments
  of $25). Total cash to the investor is $1,500 (coupons plus the $1,000
  principal), a $574.39 gain over the $925.61 price.
- **Sensitivity table (coupon 2% to 8% x YTM 3% to 9%):** a higher yield
  always means a lower price, and wherever the coupon equals the yield the
  bond prices exactly at par ($1,000) — the whole diagonal checks out.
  At the extremes, a 2% coupon with a 9% yield is worth $544.72, while an
  8% coupon with a 3% yield is worth $1,429.22.

## Data quirks (reported honestly)

- **The reference averages are not the dataset averages** (see part A
  above). Sixteen of eighteen cells differ by more than 5%, five by more
  than 25%.
- **Years of experience does not track experience level.** 1,110 Senior
  postings list under 5 years of experience and 1,378 Entry postings list
  over 8 years. The dataset is synthetic; years and level were generated
  almost independently.
- **The dataset is titled 2026 but its postings run from 2020 to 2026**
  (about 1,450–1,500 postings per year).
- **Job openings average 5.0 (5.004) per posting** (51,767 in total) —
  another sign the data is synthetic.
- **The NVIDIA Daily Return column was entirely blank** in the template
  (0 of 5,996 filled), and Adj Close differs from Close on the early rows
  (split adjustments), which is why returns use Adj Close.
- **The bond template's accrued-interest formula** uses coupon frequency
  over 365 days rather than the usual days-in-period count; I followed it
  and reported the result ($13.70) with the formula stated.

## Files

- `Krisha_Financial_Analytics_Challenge_Completed.xlsx` — the completed
  challenge workbook, in Excel. Open it in Excel; all calculated cells
  are formulas. `build_completed_workbook.py` is the script that built
  it from the blank template.
- `analysis.py` — Muse's earlier Python reproduction of the analysis
  (pandas), kept for verification only. Run it with `python3 analysis.py`.
- `charts.py` — all charts (matplotlib), reading only the result CSVs.
- `results/` — one CSV per question (q01 to q12, plus the daily return
  series q07b). These were the check targets for the workbook's figures.
- `charts/` — the chart PNGs (local only; binary files are not pushed to
  GitHub — see the portfolio card for the gallery images).

## How to reproduce

The Excel work is reproduced by opening
`Krisha_Financial_Analytics_Challenge_Completed.xlsx` in Excel and
checking the formulas; the workbook was verified against `results/`
(473 checks in LibreOffice, all matching).

The earlier Python verification can still be rerun:

```bash
python3 analysis.py   # writes results/
python3 charts.py     # writes charts/
```

Source workbook: `Financial_Analytics_Challenge_v1.xlsx` (TMU TRSM Bootcamps).
