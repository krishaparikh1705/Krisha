# Student Performance Analysis

Analyzed student performance in Jupyter notebooks using pandas and matplotlib, on the StudentsPerformance.csv dataset.

## What I did
- Cleaned and renamed columns with pandas DataFrames: parental level of education to parental education, test preparation course to test course, and lunch free/reduced to True/False
- Explored score distributions: writing score standard deviation 15.20, quartiles 57.75 / 69.00 / 79.00
- Built charts: parental education pie chart, scatter matrix of math, reading and writing scores, and bar charts by parental education
- Built a pivot table of average math score by test course and race/ethnicity, and saved it as KrishaParikhChallenge3.csv

## Findings
- Math, reading and writing scores are positively correlated, strongest for reading and writing
- Students scoring above 80 in math and reading had mean reading 89.76, vs 69.17 for all students
- Students who completed the test course had higher average math scores than non-completers in every race/ethnicity group (A to E)

## Files
- KrishaParikhChallenge3.ipynb — the full notebook
- The dataset StudentsPerformance.csv is not included here

## How to run

Open `KrishaParikhChallenge3.ipynb` in Jupyter. It expects
`StudentsPerformance.csv` in the same folder (not included here).

Author: Krisha Parikh, Toronto Metropolitan University, BComm Economics and Management Science
