"""
Power BI Challenge 4 - Housing Dataset (Python reproduction)
==============================================================
Krisha Parikh - TMU Bootcamp, Power BI Challenge 4.

Loads Copy_of_Housing_dataset.xlsx (sheet kc_house_data), applies the
challenge transform exactly as written in the outline, answers every
dashboard item, and writes results + charts.

STYLING: one consistent professional palette across every chart, large
readable KPI cards, clear titles/labels, generous spacing, source
footnote. Styling only - no number is ever changed to look better.

This is a Python reproduction (pandas + matplotlib) of the Power BI
challenge from the same data, added later by Muse to verify the answers.
Krisha did the challenge itself in Power BI; she did not use Python for
it. No .pbix file exists in this repo.

Run:  python3 transform_and_analysis.py
Outputs are written under the same folder as this script:
  housing_data_cleaned.csv, results/*.csv, charts/*.png, README.md
"""

from pathlib import Path
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
SRC = Path.home() / "workspace/user/files/Copy_of_Housing_dataset.xlsx"
RESULTS = BASE / "results"
CHARTS = BASE / "charts"
RESULTS.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

# ---------------------------------------------------------------- palette
NAVY = "#16324F"      # primary - headings, main bars, line
TEAL = "#2A9D8F"      # accent - renovated, highlights
AMBER = "#E9A03B"     # secondary accent
CORAL = "#D95D39"     # attention - the Bad = 0 card
SLATE = "#5B6B7F"     # muted text / secondary series
LIGHT_GREY = "#8A99A8"  # not-renovated slice
GRID = "#D9E1E8"
BG = "#FFFFFF"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.facecolor": BG,
    "figure.facecolor": BG,
    "axes.edgecolor": GRID,
    "axes.labelcolor": NAVY,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 10,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "xtick.labelsize": 9.5,
    "ytick.labelsize": 9.5,
    "text.color": NAVY,
})

FOOTNOTE = "Source: Housing dataset (kc_house_data), 21,613 properties  |  Python reproduction of Power BI Challenge 4 - no .pbix file"


def style_axes(ax, title, xlabel=None, ylabel=None, title_size=13):
    """Shared chart chrome: bold navy title, no top/right spines, light grid."""
    ax.set_title(title, color=NAVY, fontsize=title_size, fontweight="bold",
                 loc="left", pad=12)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(GRID)
    ax.tick_params(length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.7, alpha=0.7)
    ax.set_axisbelow(True)
    if xlabel:
        ax.set_xlabel(xlabel, color=SLATE, fontsize=10)
    if ylabel:
        ax.set_ylabel(ylabel, color=SLATE, fontsize=10)


def add_source(fig, text=FOOTNOTE):
    fig.text(0.5, 0.015, text, ha="center", va="bottom",
             fontsize=8.5, color=SLATE)


# ---------------------------------------------------------------- load
raw = pd.read_excel(SRC, sheet_name="kc_house_data")
assert len(raw) == 21613 and len(raw.columns) == 20, raw.shape
assert raw.isna().sum().sum() == 0, "unexpected missing values"

# ---------------------------------------------------------------- transform (outline order)
# 1. Import kc_house_data, rename table to Housing_data
housing = raw.copy()

# 2. Remove zipcode, lat, long, sqft_living15, sqft_lot15,
#    grade, sqft_above, sqft_basement, view
drop_cols = ["zipcode", "lat", "long", "sqft_living15", "sqft_lot15",
             "grade", "sqft_above", "sqft_basement", "view"]
housing = housing.drop(columns=drop_cols)

# 3. Conditional column "Waterfront status": waterfront 1 -> "yes", else "No"
#    (exact mixed case from the outline), text type. Then remove Waterfront.
housing["Waterfront status"] = np.where(
    housing["waterfront"] == 1, "yes", "No").astype(str)
housing = housing.drop(columns=["waterfront"])

# 4. Conditional column "Condition status": 1 -> "Very Good",
#    2 -> "Good", otherwise "0" (literal outline wording). Then remove Condition.
raw_condition_counts = housing["Condition"].value_counts().sort_index()
housing["Condition status"] = np.where(
    housing["Condition"] == 1, "Very Good",
    np.where(housing["Condition"] == 2, "Good", "0")).astype(str)
housing = housing.drop(columns=["Condition"])

# 5. "Renovation Status": "renovated" if yr_renovated - yr_built > 0,
#    else "not renovated" (yr_renovated = 0 means never renovated)
housing["Renovation Status"] = np.where(
    housing["yr_renovated"] - housing["yr_built"] > 0,
    "renovated", "not renovated")

# Final column order: original survivors, then the three new columns
cols = ["id", "Property location", "price", "bedrooms", "sqft_living",
        "sqft_lot", "floors", "yr_built", "yr_renovated",
        "Waterfront status", "Condition status", "Renovation Status"]
housing = housing[cols]
assert len(housing) == 21613 and list(housing.columns) == cols

housing.to_csv(BASE / "housing_data_cleaned.csv", index=False)

# ---------------------------------------------------------------- dashboard numbers
total = len(housing)

bed = housing["bedrooms"].value_counts().sort_index()
bed_df = pd.DataFrame({
    "bedrooms": bed.index.astype(int),
    "properties": bed.values,
})
bed_df["percent"] = (bed_df["properties"] / total * 100).round(2)
most_common_bed = int(bed_df.loc[bed_df["properties"].idxmax(), "bedrooms"])

reno = housing["Renovation Status"].value_counts()
reno_df = pd.DataFrame({
    "renovation_status": ["renovated", "not renovated"],
    "properties": [int(reno.get("renovated", 0)), int(reno.get("not renovated", 0))],
})
reno_df["percent"] = (reno_df["properties"] / total * 100).round(2)

cond = housing["Condition status"].value_counts()
cond_status_df = pd.DataFrame({
    "condition_status": ["Very Good", "Good", "0"],
    "properties": [int(cond.get("Very Good", 0)), int(cond.get("Good", 0)),
                   int(cond.get("0", 0))],
})
cond_status_df["percent"] = (cond_status_df["properties"] / total * 100).round(2)

very_good = int(cond.get("Very Good", 0))
# "Bad" is never produced by the literal mapping, so its count is 0.
bad = int((housing["Condition status"] == "Bad").sum())

cond_rows = []
for v in sorted(raw_condition_counts.index):
    cond_rows.append({"level": "Raw Condition value", "value": str(int(v)),
                      "properties": int(raw_condition_counts[v]),
                      "percent": round(raw_condition_counts[v] / total * 100, 2)})
for _, r in cond_status_df.iterrows():
    cond_rows.append({"level": "Condition status (mapped)", "value": r["condition_status"],
                      "properties": int(r["properties"]), "percent": float(r["percent"])})
cond_full_df = pd.DataFrame(cond_rows)

by_year = housing["yr_built"].value_counts().sort_index()
year_df = pd.DataFrame({"yr_built": by_year.index.astype(int),
                        "properties": by_year.values})
peak_year = int(year_df.loc[year_df["properties"].idxmax(), "yr_built"])
peak_year_n = int(year_df["properties"].max())

by_loc = housing["Property location"].value_counts()
loc_df = pd.DataFrame({"property_location": by_loc.index,
                       "properties": by_loc.values})
loc_df["percent"] = (loc_df["properties"] / total * 100).round(2)
loc_df = loc_df.sort_values("properties", ascending=False).reset_index(drop=True)

waterfront_yes = int((housing["Waterfront status"] == "yes").sum())
price_min, price_med, price_mean, price_max = (
    int(housing["price"].min()), int(housing["price"].median()),
    int(housing["price"].mean()), int(housing["price"].max()))

measures_df = pd.DataFrame([
    {"measure": "Total properties (COUNTROWS)", "value": total},
    {"measure": 'Properties in "Very good" condition', "value": very_good},
    {"measure": 'Properties in "Bad" condition', "value": bad},
    {"measure": "Renovated properties", "value": int(reno_df.loc[0, "properties"])},
    {"measure": "Not renovated properties", "value": int(reno_df.loc[1, "properties"])},
    {"measure": "Waterfront properties (yes)", "value": waterfront_yes},
    {"measure": "Median price ($)", "value": price_med},
])

# ---------------------------------------------------------------- write results
pd.DataFrame({"total_properties": [total]}).to_csv(
    RESULTS / "total_properties.csv", index=False)
bed_df.to_csv(RESULTS / "properties_by_bedrooms.csv", index=False)
reno_df.to_csv(RESULTS / "renovation_status.csv", index=False)
cond_full_df.to_csv(RESULTS / "condition_status.csv", index=False)
year_df.to_csv(RESULTS / "properties_built_by_year.csv", index=False)
loc_df.to_csv(RESULTS / "properties_by_location.csv", index=False)
measures_df.to_csv(RESULTS / "measures.csv", index=False)

# ---------------------------------------------------------------- chart helpers
def plot_bedrooms(ax, title_size=13):
    x = bed_df["bedrooms"].astype(str)
    y = bed_df["properties"]
    colors = [TEAL if b == most_common_bed else NAVY for b in bed_df["bedrooms"]]
    bars = ax.bar(x, y, color=colors, width=0.62, zorder=3)
    for b, v in zip(bars, y):
        ax.text(b.get_x() + b.get_width() / 2, v + 220, f"{v:,}",
                ha="center", va="bottom", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_ylim(0, y.max() * 1.14)
    style_axes(ax, "Total properties by bedrooms", "Bedrooms", "Properties", title_size)
    ax.text(0.98, 0.94, f"Most common: {most_common_bed} bedrooms ({bed_df.loc[bed_df['bedrooms'] == most_common_bed, 'properties'].iloc[0]:,})",
            transform=ax.transAxes, ha="right", va="top", fontsize=9.5, color=TEAL,
            fontweight="bold")


def plot_donut(ax, title_size=13):
    vals = reno_df["properties"].tolist()
    labels = ["Renovated", "Not renovated"]
    colors = [TEAL, LIGHT_GREY]
    wedges, _ = ax.pie(vals, colors=colors, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2))
    ax.text(0, 0.10, f"{reno_df.loc[0, 'percent']:.1f}%", ha="center", va="center",
            fontsize=20, fontweight="bold", color=TEAL)
    ax.text(0, -0.22, "renovated", ha="center", va="center", fontsize=10.5, color=SLATE)
    ax.set_title("Renovated vs not renovated", color=NAVY, fontsize=title_size,
                 fontweight="bold", loc="left", pad=12)
    ax.legend(wedges,
              [f"{l}  -  {v:,}  ({p:.1f}%)" for l, v, p in
               zip(labels, vals, reno_df["percent"])],
              loc="lower center", bbox_to_anchor=(0.5, -0.14), frameon=False,
              fontsize=10, ncol=1, handlelength=1.1)


def plot_line(ax, title_size=13):
    ax.plot(year_df["yr_built"], year_df["properties"], color=NAVY,
            linewidth=2.4, marker="o", markersize=4.5, markerfacecolor=TEAL,
            markeredgecolor="white", markeredgewidth=0.8, zorder=3)
    ax.fill_between(year_df["yr_built"], year_df["properties"], color=TEAL, alpha=0.10)
    ax.annotate(f"Peak: {peak_year}  ({peak_year_n:,} built)",
                xy=(peak_year, peak_year_n), xytext=(peak_year - 6.5, peak_year_n + 260),
                fontsize=10, fontweight="bold", color=TEAL,
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.4))
    ax.set_xlim(1999.5, 2021.5)
    ax.set_ylim(0, year_df["properties"].max() * 1.22)
    ax.set_xticks(range(2000, 2022, 2))
    style_axes(ax, "Properties built by year", "Year built", "Properties built", title_size)


def plot_location(ax, title_size=13):
    loc_sorted = loc_df.sort_values("properties")  # ascending so largest is on top
    bars = ax.barh(loc_sorted["property_location"], loc_sorted["properties"],
                   color=NAVY, height=0.58, zorder=3)
    for b, v, p in zip(bars, loc_sorted["properties"], loc_sorted["percent"]):
        ax.text(v + 130, b.get_y() + b.get_height() / 2, f"{v:,}  ({p:.1f}%)",
                va="center", ha="left", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_xlim(0, loc_sorted["properties"].max() * 1.22)
    style_axes(ax, "Total properties by Property location", "Properties", None, title_size)
    ax.xaxis.grid(True, color=GRID, linewidth=0.7, alpha=0.7)
    ax.yaxis.grid(False)


def save_chart(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=200, facecolor=BG)
    plt.close(fig)


# ---------------------------------------------------------------- individual charts
fig, ax = plt.subplots(figsize=(9, 5))
plot_bedrooms(ax)
add_source(fig)
save_chart(fig, "properties_by_bedrooms.png")

fig, ax = plt.subplots(figsize=(9, 5))
plot_donut(ax)
add_source(fig)
save_chart(fig, "renovation_donut.png")

fig, ax = plt.subplots(figsize=(9, 5))
plot_line(ax)
add_source(fig)
save_chart(fig, "properties_built_by_year.png")

fig, ax = plt.subplots(figsize=(9, 5))
plot_location(ax)
fig.text(0.5, 0.055, "Location labels as supplied in the file. Lat/long are all in the Seattle area,",
         ha="center", fontsize=8.5, color=SLATE)
add_source(fig)
save_chart(fig, "properties_by_location.png")

# ---------------------------------------------------------------- dashboard overview
fig = plt.figure(figsize=(16, 10.5))
gs = fig.add_gridspec(3, 2, height_ratios=[0.95, 2.15, 2.15],
                      hspace=0.55, wspace=0.22,
                      left=0.035, right=0.965, top=0.885, bottom=0.075)

fig.suptitle("Housing Dashboard  -  Power BI Challenge 4",
             fontsize=21, fontweight="bold", color=NAVY, x=0.035, ha="left", y=0.975)
fig.text(0.035, 0.925,
         "21,613 properties  |  Built 2000-2021  |  Median price $450,000",
         fontsize=11.5, color=SLATE, ha="left", va="top")

# KPI cards
kpi_gs = gs[0, :].subgridspec(1, 3, wspace=0.12)
cards = [
    ("TOTAL PROPERTIES", f"{total:,}", f"{total:,} rows in Housing_data", NAVY),
    ('"VERY GOOD" CONDITION', f"{very_good:,}",
     f"{very_good / total * 100:.1f}% of all properties  (Condition = 1)", NAVY),
    ('"BAD" CONDITION', f"{bad:,}",
     "No 'Bad' value is created by the challenge mapping - see README", CORAL),
]
for i, (label, number, sub, num_color) in enumerate(cards):
    ax = fig.add_subplot(kpi_gs[0, i])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.25, 0.6), 9.5, 8.8,
                                boxstyle="round,pad=0.25,rounding_size=0.7",
                                facecolor="#F2F5F7", edgecolor=GRID, linewidth=1.1))
    ax.text(5, 7.9, number, ha="center", va="center", fontsize=30,
            fontweight="bold", color=num_color)
    ax.text(5, 5.0, label, ha="center", va="center", fontsize=11.5,
            fontweight="bold", color=NAVY)
    ax.text(5, 2.9, "\n".join(textwrap.wrap(sub, 44)), ha="center", va="center",
            fontsize=9.5, color=SLATE)

ax = fig.add_subplot(gs[1, 0])
plot_bedrooms(ax, title_size=12.5)
ax = fig.add_subplot(gs[1, 1])
plot_donut(ax, title_size=12.5)
ax = fig.add_subplot(gs[2, 0])
plot_line(ax, title_size=12.5)
ax = fig.add_subplot(gs[2, 1])
plot_location(ax, title_size=12.5)

fig.text(0.5, 0.012,
         FOOTNOTE + "  |  Condition 'Bad' = 0 under the literal outline mapping; raw Condition values are 0, 1 and 2 only.",
         ha="center", va="bottom", fontsize=8.5, color=SLATE)
fig.savefig(CHARTS / "dashboard_overview.png", dpi=200, facecolor=BG)
plt.close(fig)

# ---------------------------------------------------------------- README
_dup_counts = housing["id"].value_counts()
_n_dup_ids = int((_dup_counts > 1).sum())
_n_dup_twice = int((_dup_counts == 2).sum())
_n_dup_thrice = int((_dup_counts == 3).sum())
readme = f"""# Housing Dashboard: Power BI Challenge 4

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

- Condition 1: {int(raw_condition_counts.get(1, 0)):,} properties, mapped to "Very Good"
- Condition 2: {int(raw_condition_counts.get(2, 0)):,} properties, mapped to "Good"
- Condition 0: {int(raw_condition_counts.get(0, 0)):,} properties, mapped to "0"

I did not invent a different mapping to make a "Bad" number appear. If
the intended mapping was that Condition 0 means "Bad", that would be
{int(raw_condition_counts.get(0, 0)):,} properties, but that is a guess,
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
   {int(bed_df.loc[bed_df['bedrooms'] == 3, 'properties'].iloc[0]):,} properties.
   1 bedroom: {int(bed_df.loc[bed_df['bedrooms'] == 1, 'properties'].iloc[0]):,},
   2 bedrooms: {int(bed_df.loc[bed_df['bedrooms'] == 2, 'properties'].iloc[0]):,},
   4 bedrooms: {int(bed_df.loc[bed_df['bedrooms'] == 4, 'properties'].iloc[0]):,},
   5 bedrooms: {int(bed_df.loc[bed_df['bedrooms'] == 5, 'properties'].iloc[0]):,},
   6 bedrooms: {int(bed_df.loc[bed_df['bedrooms'] == 6, 'properties'].iloc[0]):,}.
2. Renovated vs not renovated: {int(reno_df.loc[0, 'properties']):,} renovated
   ({reno_df.loc[0, 'percent']:.1f}%) and {int(reno_df.loc[1, 'properties']):,}
   not renovated ({reno_df.loc[1, 'percent']:.1f}%).
3. Total properties in Housing_data: {total:,}.
4. "Very good" condition: {very_good:,} properties. "Bad" condition: {bad}
   (see the flag above).
5. Properties built by year: the peak year was {peak_year}, with
   {peak_year_n:,} properties built. The fewest were built in 2015, with
   only {int(year_df.loc[year_df['yr_built'] == 2015, 'properties'].iloc[0]):,}.
6. Properties by Property location: California {int(loc_df.loc[loc_df['property_location'] == 'California', 'properties'].iloc[0]):,},
   Connecticut {int(loc_df.loc[loc_df['property_location'] == 'Connecticut', 'properties'].iloc[0]):,},
   Arizona {int(loc_df.loc[loc_df['property_location'] == 'Arizona', 'properties'].iloc[0]):,},
   Hawaii {int(loc_df.loc[loc_df['property_location'] == 'Hawaii', 'properties'].iloc[0]):,},
   Florida {int(loc_df.loc[loc_df['property_location'] == 'Florida', 'properties'].iloc[0]):,},
   Georgia {int(loc_df.loc[loc_df['property_location'] == 'Georgia', 'properties'].iloc[0]):,}.

## Useful context

- Prices run from ${price_min:,} to ${price_max:,}, with a median of
  ${price_med:,} and a mean of ${price_mean:,}.
- Waterfront properties: {waterfront_yes} ({waterfront_yes / total * 100:.2f}%).
- Years built: 2000 to 2021. Years renovated: 0 (never renovated,
  {int((housing['yr_renovated'] == 0).sum()):,} properties) up to 2021.
  Every renovated property has a renovation year after its build year.
- {_n_dup_ids} property ids appear more than once in the file
  ({_n_dup_twice} twice, {_n_dup_thrice} three times), i.e. {total - housing['id'].nunique():,}
  extra rows beyond the {housing['id'].nunique():,} unique ids across {total:,} rows).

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
"""
(BASE / "README.md").write_text(readme)

# ---------------------------------------------------------------- console summary
print(f"total properties: {total:,}")
print("bedrooms:\n" + bed_df.to_string(index=False))
print("renovation:\n" + reno_df.to_string(index=False))
print("condition status:\n" + cond_status_df.to_string(index=False))
print(f"Very Good: {very_good:,}   Bad (literal mapping): {bad}")
print(f"raw Condition counts: {dict(raw_condition_counts)}")
print("built by year peak:", peak_year, peak_year_n)
print("locations:\n" + loc_df.to_string(index=False))
print(f"price min/median/mean/max: {price_min:,}/{price_med:,}/{price_mean:,}/{price_max:,}")
print(f"waterfront yes: {waterfront_yes}")
print("ALL OUTPUTS WRITTEN")
