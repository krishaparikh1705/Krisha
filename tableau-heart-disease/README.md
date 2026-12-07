# Heart Disease Dashboard: Tableau Challenge 5

**Completed in Tableau, using Tableau. Krisha did not use Python for this challenge.**

Krisha Parikh completed this challenge in Tableau, after finishing Tableau
Bootcamp Levels 1 to 4. Each software was used for its own challenge:
Tableau with Tableau, Python with Python, SQL with SQL, Power BI with
Power BI, and Excel with Excel.

I built a dashboard on heart disease risk using CDC data, looking at background
risk factors like age, gender and race, and behavioural factors like tobacco
use, alcohol drinking and physical inactivity. I answered the 10 questions
in the challenge outline in Tableau, using stacked bar charts, dual axis
comparisons, and IF ELSE calculated fields (for example, a calculated field
that sums all "Yes" respondents for alcohol drinking and for smoking).

## The data

The data comes from the Centers for Disease Control and Prevention (CDC),
through Kaggle: "Personal Key Indicators of Heart Disease".
It is 319,795 people, 18 columns, and it was cleaned before I got it.
There were no missing values in any column.

The columns are survey answers: whether the person has heart disease,
their BMI, smoking, alcohol drinking, stroke, physical and mental health,
difficulty walking, sex, age group, race, diabetes, physical activity,
general health, sleep time, asthma, kidney disease and skin cancer.

Age groups run 18 to 24 up to 80 or older. Races are White, Black, Hispanic,
Asian, American Indian/Alaskan Native, and Other. White is by far the
biggest group (245,212 people), so White groups have the highest counts
even when their rates are not the highest. That count versus rate
difference matters in questions 3 and 4, and I give both numbers.

## How I did it (in Tableau)

I worked through the outline in Tableau, using what Bootcamp Levels 1 to 4
taught:

- Q1: the proportion and count of people with coronary heart disease
  (Bootcamp 1).
- Q2: the age group with the highest BMI, using Tableau's AVG
  (Bootcamp 1).
- Q3 and Q4: charts by race group and gender, with proportions and counts,
  for stroke and for heart disease.
- Q5 and Q6: stacked bar charts with counts and percentages, by age group
  and gender, for heart disease and for stroke.
- Q7 and Q8: dual axis charts by age group, with an IF ELSE calculated
  field summing all "Yes" respondents, for alcohol drinking and for
  smoking (Bootcamp 2).
- Q9 and Q10: the most common disease, and every disease in the dataset
  with its occurrences by gender.

## The real Tableau workbook

Krisha's real Tableau workbook is now in this folder, as
`Krisha_Parikh-_Tableau_Challenge__1.twbx`. It was built by Krisha in
Tableau, and it opens in Tableau Desktop. It contains 10 worksheets,
Q1 to Q10, and 6 dashboards: Heart disease overview, Survey overview,
Race and sex, Age and sex, Behaviour by age, and Disease burden. The
workbook bundles the cleaned survey data, and that bundled file is byte
identical to the original CDC source file used for the challenge,
`Heart_2020_cleaned_0_hnff.csv`, 319,795 rows.

## A note on the Python files in this folder — verification only, not Krisha's method

The Python files in this folder (`analysis.py`, `results/`, and the
matplotlib charts in `charts/`) were added later by Muse to reproduce and
verify the same 10 answers from the same CDC dataset. The real workbook
arrived later, and the Python files stay here only so anyone can check
the answers exactly. They are NOT Krisha's original Tableau work, and
Krisha did not use Python for this challenge.
The charts in `charts/` are matplotlib reproductions, not Tableau exports.
The answers below are the challenge answers; the Python files exist only
so anyone can check them exactly.

## Answers

1. **Heart disease: 27,373 people, 8.56% of everyone.** The other
   292,422 people (91.44%) said No.

2. **Highest BMI: age 45 to 49, mean BMI 29.49.** I used the mean, which
   is Tableau's default AVG. The median tells a slightly different story:
   the highest median BMI is age 50 to 54, at 28.32. The lowest mean BMI
   is 18 to 24, at 25.76. Both mean and median are in `q02_bmi_by_age.csv`.

3. **Strokes by race and gender: White Female has the highest number,
   4,904 cases (40.63% of all strokes).** Next is White Male, 4,380.
   By rate, not count, the highest is American Indian/Alaskan Native
   Female, 6.00% of that group, then American Indian/Alaskan Native
   Male, 5.78%, then Black Female, 5.52%. Asian groups have the lowest
   stroke rates, 1.77% Female and 1.96% Male. Total strokes: 12,069 (3.77%).

4. **Heart disease by race and gender: White Male has the highest number,
   13,695 cases, half of all heart disease cases (50.03%).** Next is
   White Female, 8,812. Yes, there is a clear difference between men
   and women: men have a higher heart disease rate than women in every
   race. The gap is smallest for Black people (7.94% Male vs 7.26%
   Female, 0.69 points) and biggest for White people (11.63% Male vs
   6.91% Female, 4.72 points). By rate, the highest group is American
   Indian/Alaskan Native Male, 11.65%, just ahead of White Male, 11.63%.
   Asian Female has the lowest rate, 2.24%.

5. **Heart disease by age and gender: the most cases are in the oldest
   groups, and mostly men.** The single biggest age and gender group is
   70 to 74 Male, 3,037 cases (11.09% of all heart disease). The age
   group with the most cases overall is 80 or older, 5,449 cases
   (2,628 Female and 2,821 Male). Men are the majority of cases in
   every age group from 45 to 49 upward, about 52% to 64% of cases.
   Two younger groups are exactly even in the data: 35 to 39 has
   148 Female and 148 Male, and 40 to 44 has
   243 Female and 243 Male.

6. **Strokes by age and gender: the most cases are in the oldest
   groups, and mostly women at the top end.** The single biggest age
   and gender group is 80 or older Female, 1,331 cases (11.03% of all
   strokes). The age group with the most strokes overall is also
   80 or older, 2,298 cases. Unlike heart disease, women are the
   majority of stroke cases in most age groups, especially 40 to 44
   (64.51% Female) and 80 or older (57.92% Female).

7. **Heart disease and alcohol: the dual axis chart shows the two
   moving in opposite directions by age.** Heart disease cases rise
   steeply with age, from 130 cases at 18 to 24 (0.62% of that age
   group) to 5,449 at 80 or older (22.56%). The number of people who
   drink alcohol peaks in middle age, 2,334 at 60 to 64, then falls
   to 682 at 80 or older. Overall, 21,777 people (6.81%) drink alcohol.
   The raw heart disease rate is lower among drinkers (5.24%) than
   non-drinkers (8.80%), but that does not mean drinking protects
   anyone: drinkers in this data are younger on average, and heart
   disease rises so sharply with age that age explains the difference.
   That is not a claim of a causal effect either way.

8. **Heart disease and smoking: smokers have about double the heart
   disease rate.** 131,908 people (41.25%) smoke. Their heart disease
   rate is 12.16%, against 6.03% for non-smokers. The dual axis chart
   shows smoking counts peaking at 60 to 74 (about 14,900 to 15,600
   per age group) while heart disease cases keep rising with age.
   Again, this is an association in survey data, not proof that
   smoking alone caused it.

9. **Most common disease: Asthma, 42,872 people (13.41%).** Then
   Diabetes, 40,802 (12.76%), Skin cancer, 29,819 (9.32%), Heart
   disease, 27,373 (8.56%), Stroke, 12,069 (3.77%), and Kidney
   disease, 11,779 (3.68%). Diabetes counts strict "Yes" only. There
   are also 6,781 people with borderline diabetes and 2,559 who had
   diabetes during pregnancy, counted separately and not in the
   40,802.

10. **Diseases by gender: heart disease is mostly men, asthma and
    stroke are mostly women.** Heart disease: 16,139 Male (58.96%)
    vs 11,234 Female. Stroke: 6,427 Female (53.25%) vs 5,642 Male.
    Asthma: 26,261 Female (61.25%) vs 16,611 Male, the biggest gender
    split of any disease. Diabetes is almost even: 20,496 Male vs
    20,306 Female. Kidney disease: 6,454 Female (54.79%) vs 5,325
    Male. Skin cancer is almost even: 15,023 Female vs 14,796 Male.

## Files

- `Krisha_Parikh-_Tableau_Challenge__1.twbx`: Krisha's real Tableau
  workbook, with 10 worksheets and 6 dashboards. Open it in Tableau
  Desktop.
- `analysis.py` — the verification script added later (see the note
  above). It is not Krisha's Tableau work.
- `results/` — one CSV per question, `q01` to `q10`, produced by the
  verification script.
- `charts/` — one PNG per question, plus `dashboard_overview.png`,
  which puts Q1, Q5, Q7 and Q9 together on one page. These are
  matplotlib reproductions, not Tableau exports.

## How to reproduce the verification (not how the challenge was done)

```bash
python3 analysis.py        # writes results/ and charts/
python3 restyle_charts.py  # applies the shared dashboard styling to the charts
```

It expects the source CSV (`Heart_2020_cleaned_0_hnff.csv`) next to the
script or at `~/workspace/user/files/Heart_2020_cleaned_0_hnff.csv`.

Author: Krisha Parikh, Toronto Metropolitan University,
BComm Economics and Management Science
