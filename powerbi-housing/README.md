# Housing Dashboard: Power BI Challenge 4

**Completed in Power BI, using Power BI. Krisha did not use Python for this challenge.**

Krisha Parikh completed this challenge in Power BI, following the challenge
outline step by step in Power BI. Each software was used for its own
challenge: Tableau with Tableau, Python with Python, SQL with SQL,
Power BI with Power BI, and Excel with Excel.

I built a dashboard on a housing dataset, looking at how many bedrooms
properties have, whether they were renovated, what condition they are in,
when they were built, and where they are.

## The real Power BI project

The real project files are now in this folder, built by Krisha in Power BI.
The project file is krishaparikh_powerbichallenge.pbip at the folder root,
the report folder is Housing.Report, holding definition.pbir and
report.json, with the theme at Housing.Report/BaseThemes/CY19SU12.json,
and the model folder is Housing.SemanticModel, holding definition.pbism
and model.bim. The report has one page, Housing overview, with nine visuals: a title,
cards for Total listings, Very Good condition and Bad condition, a bar
chart of listings by bedroom count, a donut of listings by renovation
status, a line chart of listings by year built, a filled map of listings
by state, and a footnote about the condition codes. The theme uses her
portfolio colours, teal, coral and navy. The model has one table,
Housing_data, with twelve columns, and three measures. Total properties
counts the rows in Housing_data. Very Good condition counts Total
properties where Condition status is Very Good. Bad condition counts
Total properties where Condition status is 0. The model reads the
kc_house_data sheet from an embedded Excel workbook, and that embedded
workbook is byte identical to the source file
Copy_of_Housing_dataset.xlsx, so the project now opens with the same
data she started from. The project structure is complete.

## The data

The file is the King County style housing data, sheet kc_house_data:
21,613 properties, 20 columns. There were no missing values in any column.

One thing to know: the years built run 2000 to 2021, not 1900 to 2015 like
the classic King County dataset, so this is a filtered or updated version
of that data, not the original.

## How I transformed it (in Power BI)

I followed the challenge outline step by step:

1. Imported kc_house_data and renamed the table to Housing_data.
2. Removed zipcode, lat, long, sqft_living15, sqft_lot15, grade,
   sqft_above, sqft_basement and view.
3. Added "Waterfront status" from waterfront: 1 becomes "yes", anything
   else becomes "No". Then I removed the Waterfront column.
4. Added "Condition status" from Condition: 1 becomes "Very Good",
   2 becomes "Good", anything else becomes "0", exactly as the outline
   says. Then I removed the Condition column.
5. Added "Renovation Status": "renovated" when yr_renovated minus
   yr_built is more than 0, otherwise "not renovated". A yr_renovated
   of 0 means the property was never renovated.

The cleaned table is Housing_data after these steps. The verification
script in this folder reproduces the same cleaned table as
housing_data_cleaned.csv (see the note below), so anyone can check the
numbers.

## An honest flag: the "Bad" condition, resolved in her report

The dashboard step asks for a card counting properties in "Bad"
condition, and her report answers it. The footnote on her report page
says Condition 0 is treated as Bad, and the Bad condition card uses
that measure. So in her report Bad means Condition 0, and the count is
3,485 properties. I recomputed that count from the source file and from
the cleaned table, and both give 3,485.

Here are the raw counts so you can see it plainly:

- Condition 1: 15,071 properties, mapped to "Very Good"
- Condition 2: 3,057 properties, mapped to "Good"
- Condition 0: 3,485 properties, treated as "Bad" in her report

## Another honest flag: Property location

The "Property location" column holds six US state names, but the houses
are not actually spread across those states. Every latitude is between
47.16 and 47.78 and every longitude is between -122.52 and -121.32, and
every zipcode starts with 98, which is the Seattle / King County area.
So the location labels look relabelled or synthetic, and the map chart
shows the counts by the labels as supplied in the file. I did not draw
a real map of the United States from them, because that would be
misleading.

## Dashboard answers

1. Total properties by bedrooms: 3 bedrooms is the most common,
   9,824 properties.
   1 bedroom: 274,
   2 bedrooms: 2,760,
   4 bedrooms: 6,882,
   5 bedrooms: 1,601,
   6 bedrooms: 272.
2. Renovated vs not renovated: 10,360 renovated
   (47.9%) and 11,253
   not renovated (52.1%).
3. Total properties in Housing_data: 21,613.
4. "Very good" condition: 15,071 properties. "Bad" condition: 3,485
   properties (Condition 0, treated as Bad in her report).
5. Properties built by year: the peak year was 2007, with
   1,787 properties built. The fewest were built in 2015, with
   only 38.
6. Properties by Property location: California 6,561,
   Connecticut 6,302,
   Arizona 5,303,
   Hawaii 1,644,
   Florida 1,058,
   Georgia 745.

## Useful context

- Prices run from $75,000 to $7,700,000, with a median of
  $450,000 and a mean of $540,088.
- Waterfront properties: 163 (0.75%).
- Years built: 2000 to 2021. Years renovated: 0 (never renovated,
  11,253 properties) up to 2021.
  Every renovated property has a renovation year after its build year.
- 176 property ids appear more than once in the file
  (175 twice, 1 three times), i.e. 177
  extra rows beyond the 21,436 unique ids across 21,613 rows).

## A note on the Python files in this folder — verification only, not Krisha's method

The Python files in this folder (`transform_and_analysis.py`, `results/`,
and the matplotlib charts in `charts/`) were added later by Muse to
reproduce and verify the same transform and dashboard answers from the
same data, because the real report files arrived later. They are NOT Krisha's original Power BI work, and Krisha
did not use Python for this challenge. The `dashboard_overview.png` in
`charts/` is a matplotlib reproduction, not a Power BI export. The real
project files are in this folder now, report and model together, so the
project structure is complete.

## How to reproduce the verification (not how the challenge was done)

```bash
python3 transform_and_analysis.py   # regenerates housing_data_cleaned.csv, results/, charts/ and this README
```

It expects the source workbook at `~/workspace/user/files/Copy_of_Housing_dataset.xlsx`
(sheet `kc_house_data`).

Author: Krisha Parikh, Toronto Metropolitan University,
BComm Economics and Management Science
