# Housing Dashboard: Power BI Challenge 4

**Completed in Power BI, using Power BI. Krisha did not use Python for this challenge.**

Krisha Parikh completed this challenge in Power BI, following the challenge
outline step by step in Power BI. Each software was used for its own
challenge: Tableau with Tableau, Python with Python, SQL with SQL,
Power BI with Power BI, and Excel with Excel.

I built a dashboard on a housing dataset, looking at how many bedrooms
properties have, whether they were renovated, what condition they are in,
when they were built, and where they are.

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

## An honest flag: the "Bad" condition

The dashboard step asks for a card counting properties in "Bad"
condition, but the transform above never creates a "Bad" value. In this
file Condition only ever takes the values 0, 1 and 2, and the mapping
turns 1 into "Very Good", 2 into "Good", and everything else into "0".
So under the literal mapping the "Bad" card is 0.

Here are the raw counts so you can see it plainly:

- Condition 1: 15,071 properties, mapped to "Very Good"
- Condition 2: 3,057 properties, mapped to "Good"
- Condition 0: 3,485 properties, mapped to "0"

I did not invent a different mapping to make a "Bad" number appear. If
the intended mapping was that Condition 0 means "Bad", that would be
3,485 properties, but that is a guess,
not what the outline says.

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
4. "Very good" condition: 15,071 properties. "Bad" condition: 0
   (see the flag above).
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
same data, because the original Power BI workbook (.pbix) is not included
in this repo. They are NOT Krisha's original Power BI work, and Krisha
did not use Python for this challenge. The `dashboard_overview.png` in
`charts/` is a matplotlib reproduction, not a Power BI export. There is
no .pbix file in this repo.

## How to reproduce the verification (not how the challenge was done)

```bash
python3 transform_and_analysis.py   # regenerates housing_data_cleaned.csv, results/, charts/ and this README
```

It expects the source workbook at `~/workspace/user/files/Copy_of_Housing_dataset.xlsx`
(sheet `kc_house_data`).

Author: Krisha Parikh, Toronto Metropolitan University,
BComm Economics and Management Science
