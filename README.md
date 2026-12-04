# Krisha Parikh — Bootcamp Challenge Work

I'm Krisha Parikh, a Toronto Metropolitan University graduate (Bachelor of
Commerce, Economics and Management Science, Co-op). This repo holds my five
bootcamp challenge projects: the analysis, the scripts that reproduce it,
and the result files. Each folder has its own README with the full write-up,
the numbers, and the honest notes on what did not work cleanly.

## The five challenges

| Challenge | Folder | What it is | Software |
|---|---|---|---|
| Student Performance Analysis | [student-performance-analysis](student-performance-analysis/) | Student test scores: cleaning, distributions, charts and a pivot table in a Jupyter notebook | Jupyter, Python (pandas, matplotlib) |
| SQL Challenge 5 | [sql-challenge-5](sql-challenge-5/) | Sample supermarket data: 3 tables with relationships, 10 questions in SQL | SQL (SQLite) |
| Tableau Challenge 5: Heart Disease | [tableau-heart-disease](tableau-heart-disease/) | CDC heart disease data: background and behavioural risk factors, dashboard charts | Python reproduction (pandas, matplotlib) — no Tableau workbook file |
| Power BI Challenge 4: Housing | [powerbi-housing](powerbi-housing/) | King County style housing data: bedrooms, renovations, condition, year built, location | Python reproduction (pandas, matplotlib) — no Power BI workbook file |
| Excel Financial Analytics | [excel-financial-analytics](excel-financial-analytics/) | AI job market salaries, NVIDIA stock analysis and portfolio scenarios, bond pricing and duration | Python reproduction of the Excel challenge (pandas, matplotlib) |

## How to run each analysis

```bash
# Student Performance — open the notebook in Jupyter
# (it expects StudentsPerformance.csv next to it; not included here)
jupyter notebook student-performance-analysis/KrishaParikhChallenge3.ipynb

# SQL Challenge 5 — rebuild the database, then run the queries in challenge5.sql
cd sql-challenge-5
python3 load_data.py          # builds challenge5.db from data/*.csv (not included)
# the CREATE TABLE statements at the top of challenge5.sql are already
# applied by the loader; run the ten queries below them against challenge5.db

# Tableau Heart Disease — reproduces results/ and charts/
cd tableau-heart-disease
python3 analysis.py
python3 restyle_charts.py    # applies the shared dashboard styling to the charts

# Power BI Housing — regenerates the cleaned data, results/, charts/ and the README
cd powerbi-housing
python3 transform_and_analysis.py

# Excel Financial Analytics — reproduces results/, then the charts
cd excel-financial-analytics
python3 analysis.py
python3 charts.py
```

## Data notes

The source datasets are **not included** in this repo. Each folder's README
names its source file:

- Student Performance: `StudentsPerformance.csv` (not included)
- SQL Challenge 5: `Customers.csv`, `Orders.csv`, `Sales.csv` in a `data/`
  folder (Kaggle sample supermarket dataset, not included)
- Tableau Heart Disease: `Heart_2020_cleaned_0_hnff.csv` (CDC data via
  Kaggle, not included)
- Power BI Housing: `Copy_of_Housing_dataset.xlsx`, sheet `kc_house_data`
  (the cleaned table is included as `housing_data_cleaned.csv`)
- Excel Financial Analytics: `Financial_Analytics_Challenge_v1.xlsx`
  (TMU TRSM Bootcamps, not included)

## Honest notes

Each project keeps the problems visible instead of hiding them:

- **SQL Challenge 5 — the join is broken in the data.** `Sales.Order_Code`
  does not match `Orders.Order_ID` for 1,078 of the 5,004 sale lines, so
  the two columns cannot be a true one-to-one link. Query 6 joins
  Customers straight to Sales on `Customer_ID` so no rows are silently
  dropped. The foreign key is still declared as instructed, and the load
  runs with foreign-key enforcement off.
- **Tableau Heart Disease — the drinker result is age confounding, not a
  finding.** The raw heart disease rate is lower among drinkers, but
  drinkers in this data are younger on average and heart disease rises
  sharply with age. No causal claim either way. This is a Python
  reproduction of the Tableau challenge; there is no `.twb` or `.twbx`
  workbook file here.
- **Power BI Housing — the "Bad" condition card is 0, and the locations
  are not real.** The challenge mapping never creates a "Bad" value
  (Condition only takes 0, 1 and 2), so the card is 0 under the literal
  mapping. The "Property location" labels are six US state names, but
  every property sits in the Seattle / King County area by latitude,
  longitude and zipcode, so the labels look relabelled or synthetic. This
  is a Python reproduction of the Power BI challenge; there is no `.pbix`
  file here.
- **Excel Financial Analytics — the reference sheet does not match the
  dataset.** In 13 of the 18 role-by-level cells, the "True Average Salary
  per Role" reference average is higher than the dataset average, and 16
  of 18 differ by more than 5%. The bond model assumes a semi-annual
  coupon frequency (the template left it blank) and labels that
  assumption. The NVIDIA Daily Return column was entirely blank in the
  template, so the returns were calculated from Adj Close.

Author: Krisha Parikh, Toronto Metropolitan University,
BComm Economics and Management Science
