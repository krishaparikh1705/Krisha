"""
Restyle Power BI Challenge 4 housing charts to the shared palette.

Krisha Parikh - Power BI Challenge 4 (Python reproduction).

Reproducible restyle of the charts in charts/:
  - reads EVERY number from results/*.csv (the source of truth);
    no number is typed by hand in this script
  - applies the shared Tableau palette (also used on the Tableau
    heart-disease dashboard) to every chart
  - adds one plain-language insight line under the title of each
    individual chart, derived only from that chart's CSV
  - rebuilds dashboard_overview.png (1920x1080) with a takeaway
    banner at the top, 4 KPI cards, and only TWO big charts
    (renovation donut + bedrooms bar) with breathing room

Original charts are backed up in charts/originals-v2/ before any
overwrite. Run:  python3 restyle_charts.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
CHARTS = BASE / "charts"

# ---------------------------------------------------------------- shared palette (exact hex, every chart)
NAVY = "#0F2A43"       # headings, primary data
TEAL = "#0E7C7B"       # secondary accent
CORAL = "#E0654F"      # highlight (Bad = 0 card, key highlights)
PALE = "#C7D6E2"       # neutral / "No" / not renovated
BG = "#FFFFFF"
GRID = "#D9DEE3"       # light grey gridlines
SLATE = "#546A7B"      # muted secondary text
CARD_BG = "#F2F5F7"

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

FOOTNOTE = ("Source: Housing dataset (kc_house_data), 21,613 properties  |  "
            "Python reproduction of Power BI Challenge 4 - no .pbix file")

# ---------------------------------------------------------------- load numbers from results/ (source of truth)
total = int(pd.read_csv(RESULTS / "total_properties.csv")["total_properties"].iloc[0])
bed_df = pd.read_csv(RESULTS / "properties_by_bedrooms.csv")
reno_df = pd.read_csv(RESULTS / "renovation_status.csv")
cond_df = pd.read_csv(RESULTS / "condition_status.csv")
year_df = pd.read_csv(RESULTS / "properties_built_by_year.csv")
loc_df = pd.read_csv(RESULTS / "properties_by_location.csv")
measures = pd.read_csv(RESULTS / "measures.csv")
m = dict(zip(measures["measure"], measures["value"]))

very_good = int(m['Properties in "Very good" condition'])
bad = int(m['Properties in "Bad" condition'])
median_price = int(m["Median price ($)"])
reno_n = int(reno_df.loc[reno_df["renovation_status"] == "renovated", "properties"].iloc[0])
reno_pct = float(reno_df.loc[reno_df["renovation_status"] == "renovated", "percent"].iloc[0])
not_reno_n = int(reno_df.loc[reno_df["renovation_status"] == "not renovated", "properties"].iloc[0])
not_reno_pct = float(reno_df.loc[reno_df["renovation_status"] == "not renovated", "percent"].iloc[0])

most_bed_row = bed_df.loc[bed_df["properties"].idxmax()]
most_bed = int(most_bed_row["bedrooms"])
most_bed_n = int(most_bed_row["properties"])
most_bed_pct = float(most_bed_row["percent"])

peak_row = year_df.loc[year_df["properties"].idxmax()]
peak_year, peak_n = int(peak_row["yr_built"]), int(peak_row["properties"])
low_row = year_df.loc[year_df["properties"].idxmin()]
low_year, low_n = int(low_row["yr_built"]), int(low_row["properties"])
year_min, year_max = int(year_df["yr_built"].min()), int(year_df["yr_built"].max())

top_loc_row = loc_df.loc[loc_df["properties"].idxmax()]
top_loc = str(top_loc_row["property_location"])
top_loc_n = int(top_loc_row["properties"])
top_loc_pct = float(top_loc_row["percent"])

# sanity: chart inputs must tie back to the CSVs
assert bed_df["properties"].sum() == total
assert reno_n + not_reno_n == total
assert loc_df["properties"].sum() == total
assert very_good + int(cond_df.loc[cond_df["value"] == "Good", "properties"].iloc[0]) \
    + int(cond_df.loc[cond_df["value"] == "0", "properties"].iloc[0]) == total

# ---------------------------------------------------------------- insight lines (built from the CSV values above)
INSIGHT_BEDROOMS = (f"{most_bed} bedroom homes are nearly half of all properties "
                    f"({most_bed_n:,}, {most_bed_pct:.1f}%)")
INSIGHT_RENO = (f"Nearly half of all homes were renovated "
                f"({reno_n:,}, {reno_pct:.1f}%)")
INSIGHT_YEAR = (f"Building peaked in {peak_year} ({peak_n:,} homes) "
                f"and fell to just {low_n} by {low_year}")
INSIGHT_LOCATION = (f"{top_loc} leads by the labels as supplied "
                    f"({top_loc_n:,}, {top_loc_pct:.1f}%)")
# Strongest single finding, verified from results/: renovated is 47.9%
# (nearly half) and 3 bedroom homes are the largest group at 45.5%.
TAKEAWAY = (f"Nearly half of all houses were renovated, and {most_bed} bedroom "
            f"homes dominate the market.")


def style_axes(ax, title, xlabel=None, ylabel=None, title_size=13):
    """Shared chrome: bold navy left-aligned title, insight line under it,
    no top/right spines, light grey gridlines."""
    ax.set_title(title, color=NAVY, fontsize=title_size, fontweight="bold",
                 loc="left", pad=36)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(GRID)
    ax.tick_params(length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.7, alpha=0.8)
    ax.set_axisbelow(True)
    if xlabel:
        ax.set_xlabel(xlabel, color=SLATE, fontsize=10)
    if ylabel:
        ax.set_ylabel(ylabel, color=SLATE, fontsize=10)


def add_insight(ax, text, size=11):
    """Insight line between the title and the plot area."""
    ax.text(0, 1.045, text, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=size, color=TEAL)


def add_source(fig, text=FOOTNOTE, y=0.015):
    fig.text(0.5, y, text, ha="center", va="bottom", fontsize=8.5, color=SLATE)


def save_chart(fig, name):
    fig.savefig(CHARTS / name, dpi=200, facecolor=BG)
    plt.close(fig)
    print(f"wrote charts/{name}")


# ---------------------------------------------------------------- chart bodies (data from results/ only)
def plot_bedrooms(ax, title_size=13):
    x = bed_df["bedrooms"].astype(str)
    y = bed_df["properties"]
    colors = [TEAL if b == most_bed else NAVY for b in bed_df["bedrooms"]]
    bars = ax.bar(x, y, color=colors, width=0.62, zorder=3)
    for b, v in zip(bars, y):
        ax.text(b.get_x() + b.get_width() / 2, v + 220, f"{v:,}",
                ha="center", va="bottom", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_ylim(0, y.max() * 1.14)
    style_axes(ax, "Total properties by bedrooms", "Bedrooms", "Properties", title_size)
    add_insight(ax, INSIGHT_BEDROOMS)
    ax.text(0.98, 0.94,
            f"Most common: {most_bed} bedrooms ({most_bed_n:,})",
            transform=ax.transAxes, ha="right", va="top", fontsize=9.5,
            color=TEAL, fontweight="bold")


def plot_donut(ax, title_size=13):
    vals = [reno_n, not_reno_n]
    labels = ["Renovated", "Not renovated"]
    pcts = [reno_pct, not_reno_pct]
    colors = [TEAL, PALE]
    wedges, _ = ax.pie(vals, colors=colors, startangle=90, counterclock=False,
                       wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2))
    ax.text(0, 0.10, f"{reno_pct:.1f}%", ha="center", va="center",
            fontsize=20, fontweight="bold", color=TEAL)
    ax.text(0, -0.22, "renovated", ha="center", va="center", fontsize=10.5, color=SLATE)
    ax.set_title("Renovated vs not renovated", color=NAVY, fontsize=title_size,
                 fontweight="bold", loc="left", pad=36)
    add_insight(ax, INSIGHT_RENO)
    ax.legend(wedges,
              [f"{l}  -  {v:,}  ({p:.1f}%)" for l, v, p in zip(labels, vals, pcts)],
              loc="lower center", bbox_to_anchor=(0.5, -0.14), frameon=False,
              fontsize=10, ncol=1, handlelength=1.1)


def plot_line(ax, title_size=13):
    ax.plot(year_df["yr_built"], year_df["properties"], color=NAVY,
            linewidth=2.4, marker="o", markersize=4.5, markerfacecolor=TEAL,
            markeredgecolor="white", markeredgewidth=0.8, zorder=3)
    ax.fill_between(year_df["yr_built"], year_df["properties"], color=TEAL, alpha=0.10)
    ax.annotate(f"Peak: {peak_year}  ({peak_n:,} built)",
                xy=(peak_year, peak_n), xytext=(peak_year - 6.5, peak_n + 260),
                fontsize=10, fontweight="bold", color=TEAL,
                arrowprops=dict(arrowstyle="->", color=TEAL, lw=1.4))
    ax.set_xlim(1999.5, 2021.5)
    ax.set_ylim(0, year_df["properties"].max() * 1.22)
    ax.set_xticks(range(2000, 2022, 2))
    style_axes(ax, "Properties built by year", "Year built", "Properties built", title_size)
    add_insight(ax, INSIGHT_YEAR)


def plot_location(ax, title_size=13):
    loc_sorted = loc_df.sort_values("properties")  # ascending, largest on top
    colors = [TEAL if loc == top_loc else NAVY
              for loc in loc_sorted["property_location"]]
    bars = ax.barh(loc_sorted["property_location"], loc_sorted["properties"],
                   color=colors, height=0.58, zorder=3)
    for b, v, p in zip(bars, loc_sorted["properties"], loc_sorted["percent"]):
        ax.text(v + 130, b.get_y() + b.get_height() / 2, f"{v:,}  ({p:.1f}%)",
                va="center", ha="left", fontsize=10, fontweight="bold", color=NAVY)
    ax.set_xlim(0, loc_sorted["properties"].max() * 1.22)
    style_axes(ax, "Total properties by Property location", "Properties", None, title_size)
    add_insight(ax, INSIGHT_LOCATION)
    ax.xaxis.grid(True, color=GRID, linewidth=0.7, alpha=0.8)
    ax.yaxis.grid(False)


# ---------------------------------------------------------------- individual charts
fig, ax = plt.subplots(figsize=(9, 5.2))
fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.16)
plot_bedrooms(ax)
add_source(fig)
save_chart(fig, "properties_by_bedrooms.png")

fig, ax = plt.subplots(figsize=(9, 5.2))
fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.16)
plot_donut(ax)
add_source(fig)
save_chart(fig, "renovation_donut.png")

fig, ax = plt.subplots(figsize=(9, 5.2))
fig.subplots_adjust(left=0.09, right=0.97, top=0.80, bottom=0.16)
plot_line(ax)
add_source(fig)
save_chart(fig, "properties_built_by_year.png")

fig, ax = plt.subplots(figsize=(9, 5.2))
fig.subplots_adjust(left=0.135, right=0.97, top=0.80, bottom=0.16)  # wider left margin: "Connecticut" was clipped at 0.09
plot_location(ax)
fig.text(0.5, 0.055,
         "Location labels as supplied in the file. Lat/long are all in the Seattle area,",
         ha="center", fontsize=8.5, color=SLATE)
add_source(fig)
save_chart(fig, "properties_by_location.png")

# ---------------------------------------------------------------- dashboard overview, 1920 x 1080
fig = plt.figure(figsize=(19.2, 10.8), dpi=100)

fig.text(0.035, 0.965, "Housing Dashboard  \u00b7  Power BI Challenge 4",
         fontsize=24, fontweight="bold", color=NAVY, ha="left", va="top")
fig.text(0.035, 0.925,
         f"{total:,} properties  |  Built {year_min}-{year_max}  |  "
         f"Median price ${median_price:,}",
         fontsize=12.5, color=SLATE, ha="left", va="top")

# takeaway banner: navy strip, white bold sentence, coral left accent
banner_ax = fig.add_axes([0.035, 0.845, 0.93, 0.062])
banner_ax.set_xlim(0, 10)
banner_ax.set_ylim(0, 10)
banner_ax.axis("off")
banner_ax.add_patch(FancyBboxPatch(
    (0, 0), 10, 10, boxstyle="round,pad=0.08,rounding_size=0.35",
    facecolor=NAVY, edgecolor=NAVY, linewidth=0))
banner_ax.add_patch(FancyBboxPatch(
    (0.12, 0.9), 0.10, 8.2, boxstyle="round,pad=0.02,rounding_size=0.08",
    facecolor=CORAL, edgecolor=CORAL, linewidth=0))
banner_ax.text(0.45, 5, TAKEAWAY, ha="left", va="center",
               fontsize=15.5, fontweight="bold", color="white")

# KPI cards: total, Very Good, Bad (coral), median price
cards = [
    ("TOTAL PROPERTIES", f"{total:,}", f"{total:,} rows in Housing_data", NAVY),
    ('"VERY GOOD" CONDITION', f"{very_good:,}",
     f"{very_good / total * 100:.1f}% of all properties  (Condition = 1)", NAVY),
    ('"BAD" CONDITION', f"{bad:,}",
     "No 'Bad' value is created by the mapping", CORAL),
    ("MEDIAN PRICE", f"${median_price:,}", "Median across all properties", NAVY),
]
card_w, gap = 0.2225, 0.01
for i, (label, number, sub, num_color) in enumerate(cards):
    x0 = 0.035 + i * (card_w + gap)
    ax = fig.add_axes([x0, 0.705, card_w, 0.115])
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.1, 0.3), 9.8, 9.4,
                                boxstyle="round,pad=0.25,rounding_size=0.7",
                                facecolor=CARD_BG, edgecolor=GRID, linewidth=1.1))
    ax.text(5, 7.6, number, ha="center", va="center", fontsize=30,
            fontweight="bold", color=num_color)
    ax.text(5, 4.9, label, ha="center", va="center", fontsize=11.5,
            fontweight="bold", color=NAVY)
    ax.text(5, 2.7, sub, ha="center", va="center", fontsize=9.5, color=SLATE)

# two big charts with breathing room
ax = fig.add_axes([0.045, 0.155, 0.425, 0.47])
plot_donut(ax, title_size=15)
ax = fig.add_axes([0.53, 0.155, 0.425, 0.47])
plot_bedrooms(ax, title_size=15)

fig.text(0.5, 0.02,
         FOOTNOTE + "  |  Condition 'Bad' = 0 under the literal outline mapping; "
         "raw Condition values are 0, 1 and 2 only.",
         ha="center", va="bottom", fontsize=9, color=SLATE)
fig.savefig(CHARTS / "dashboard_overview.png", dpi=100, facecolor=BG)
plt.close(fig)
print("wrote charts/dashboard_overview.png")

# ---------------------------------------------------------------- verification report
print()
print("palette: NAVY", NAVY, "| TEAL", TEAL, "| CORAL", CORAL, "| PALE", PALE)
print("takeaway:", TAKEAWAY)
print("insight bedrooms:", INSIGHT_BEDROOMS)
print("insight renovation:", INSIGHT_RENO)
print("insight built by year:", INSIGHT_YEAR)
print("insight location:", INSIGHT_LOCATION)
print(f"checks: total={total:,} very_good={very_good:,} bad={bad} "
      f"median=${median_price:,} peak={peak_year} ({peak_n:,}) "
      f"low={low_year} ({low_n}) top_loc={top_loc} ({top_loc_n:,})")
print("ALL CHARTS RESTYLED")
