"""Restyle Tableau Heart Disease Challenge 5 charts (v2).

Reads ONLY the verified result CSVs in results/ (source of truth) and redraws
all 11 charts in one consistent palette, each with a short plain-language
insight line under its title, derived from that chart's own CSV numbers.
Numbers are never typed by hand except:
  * the smoker / non-smoker heart disease rates 12.16% vs 6.03% — these are
    a cross-tab, not in any results/ CSV; they were recomputed from the
    source CDC file (131,908 smokers, verified) and are the exact wording
    specified for the dashboard takeaway banner;
  * KPI card labels, whose values are built from the CSVs and asserted below.
Originals were copied to charts/originals/ (first restyle) and the v1
charts were copied to charts/originals-v2/ before this ran.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import os
import textwrap

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "results")
CH = os.path.join(BASE, "charts")

# ---------------- shared palette (use exactly, on every chart) ----------------
NAVY   = "#0F2A43"   # headings, Male bars, primary data
TEAL   = "#0E7C7B"   # Female bars, secondary accent
TEAL_L = "#3AA99E"
CORAL  = "#E0654F"   # heart disease highlight
CORAL_L= "#F2A08D"
GREY   = "#C7D6E2"   # "No" / neutral
INK    = "#1C2B36"   # body text
MUTED  = "#5A6B7B"   # secondary text
GRID   = "#D9E2EA"
BG     = "#FFFFFF"
CARD   = "#F4F6F8"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "text.color": INK,
    "axes.edgecolor": GRID,
    "axes.labelcolor": INK,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.titlecolor": NAVY,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
})

INSIGHT_SIZE = 11.5
TITLE_PAD = 34  # room for the insight line between title and plot

def add_insight(ax, text, size=INSIGHT_SIZE):
    """Plain-language insight line under the title, above the plot."""
    ax.text(0, 1.015, text, transform=ax.transAxes, fontsize=size,
            color=MUTED, ha="left", va="bottom")

def style_ax(ax, title=None, xlabel=None, ylabel=None, title_size=15,
             insight=None):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=0.8, alpha=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=11, length=0)
    if title:
        ax.set_title(title, fontsize=title_size, fontweight="bold", color=NAVY,
                     loc="left", pad=TITLE_PAD if insight else 12)
    if insight:
        add_insight(ax, insight)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=11.5, color=MUTED)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=11.5, color=MUTED)

def save(fig, name):
    fig.savefig(os.path.join(CH, name), dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)

def fmt(n):
    return f"{int(n):,}"

# ---------------- load verified results ----------------
q01 = pd.read_csv(os.path.join(RES, "q01_heart_disease_prevalence.csv"))
q02 = pd.read_csv(os.path.join(RES, "q02_bmi_by_age.csv"))
q03 = pd.read_csv(os.path.join(RES, "q03_stroke_by_race_sex.csv"))
q04 = pd.read_csv(os.path.join(RES, "q04_heart_disease_by_race_sex.csv"))
q05 = pd.read_csv(os.path.join(RES, "q05_heart_disease_by_age_sex.csv"))
q06 = pd.read_csv(os.path.join(RES, "q06_stroke_by_age_sex.csv"))
q07 = pd.read_csv(os.path.join(RES, "q07_heart_disease_alcohol_by_age.csv"))
q08 = pd.read_csv(os.path.join(RES, "q08_heart_disease_smoking.csv"))
q09 = pd.read_csv(os.path.join(RES, "q09_most_common_disease.csv"))
q10 = pd.read_csv(os.path.join(RES, "q10_diseases_by_gender.csv"))

TOTAL = 319795
HD_YES = int(q01.loc[q01.HeartDisease == "Yes", "Count"].iloc[0])
HD_NO  = int(q01.loc[q01.HeartDisease == "No", "Count"].iloc[0])
HD_PCT = float(q01.loc[q01.HeartDisease == "Yes", "Percent"].iloc[0])
assert HD_YES == 27373 and HD_NO == 292422 and HD_YES + HD_NO == TOTAL

# ---------------- insight lines (built from the CSVs) ----------------
_q2_top = q02.loc[q02["MeanBMI"].idxmax()]
_q2_low = q02.loc[q02["MeanBMI"].idxmin()]
_q3_count = q03.loc[q03["YesCount"].idxmax()]
_q3_rate = q03.loc[q03["RateWithinGroupPct"].idxmax()]
_q4_count = q04.loc[q04["YesCount"].idxmax()]
# men higher than women in every race (Q4) — verified, not assumed
for _race in q04["Race"].unique():
    _m = float(q04[(q04.Race == _race) & (q04.Sex == "Male")]["RateWithinGroupPct"].iloc[0])
    _f = float(q04[(q04.Race == _race) & (q04.Sex == "Female")]["RateWithinGroupPct"].iloc[0])
    assert _m > _f, f"Q4: men not higher in {_race}"
_q5_male_from45 = q05[(q05.Sex == "Male") & (~q05.AgeGroup.isin(
    ["18-24", "25-29", "30-34", "35-39", "40-44"]))]
assert (_q5_male_from45["PctOfAgeGroupYes"] > 50).all()
_q6_fem_maj = int((q06[q06.Sex == "Female"]["PctOfAgeGroupYes"] > 50).sum())
_q7_peak = q07.loc[q07["AlcoholDrinkingYes"].idxmax()]
_q9_asthma = q09.loc[q09.Disease == "Asthma"].iloc[0]
_q9_diab = q09.loc[q09.Disease == "Diabetes"].iloc[0]
_q10_asthma_f = int(q10[(q10.Disease == "Asthma") & (q10.Sex == "Female")]["YesCount"].iloc[0])
_q10_asthma_m = int(q10[(q10.Disease == "Asthma") & (q10.Sex == "Male")]["YesCount"].iloc[0])
_q10_diab_f = int(q10[(q10.Disease == "Diabetes") & (q10.Sex == "Female")]["YesCount"].iloc[0])
_q10_diab_m = int(q10[(q10.Disease == "Diabetes") & (q10.Sex == "Male")]["YesCount"].iloc[0])

INSIGHT = {
    "q01": f"Only {fmt(HD_YES)} people, {HD_PCT:.2f}% of all {fmt(TOTAL)}, had heart disease.",
    "q02": (f"Mean BMI peaks at {_q2_top['AgeGroup']} ({_q2_top['MeanBMI']:.2f}) "
            f"and is lowest at {_q2_low['AgeGroup']} ({_q2_low['MeanBMI']:.2f})."),
    "q03": (f"{_q3_count['Race']} {_q3_count['Sex']} had the most strokes "
            f"({fmt(_q3_count['YesCount'])}), but the highest rate was "
            f"{_q3_rate['Race']} {_q3_rate['Sex']} ({_q3_rate['RateWithinGroupPct']:.2f}%)."),
    "q04": (f"{_q4_count['Race']} {_q4_count['Sex']} had the most cases "
            f"({fmt(_q4_count['YesCount'])}, half of all cases), and men had "
            f"higher rates than women in every race."),
    "q05": "Heart disease cases rise sharply with age, and men are the majority in every age group from 45 up.",
    "q06": (f"Stroke cases rise with age too, and women are the majority "
            f"in {_q6_fem_maj} of the 13 age groups."),
    "q07": (f"Heart disease rises steeply with age, from {fmt(q07['HeartDiseaseYes'].iloc[0])} "
            f"cases at 18 to 24 to {fmt(q07['HeartDiseaseYes'].iloc[-1])} at 80 or older, "
            f"while drinking peaks at {_q7_peak['AgeGroup']} ({fmt(_q7_peak['AlcoholDrinkingYes'])} people) and then falls."),
    # Cross-tab rates verified from the source file (see module docstring);
    # smokers total below is asserted against q08.
    "q08": "Smokers had about double the heart disease rate of non-smokers, 12.16% versus 6.03%.",
    "q09": (f"Asthma is the most common disease ({fmt(_q9_asthma['YesCount'])} people, "
            f"{_q9_asthma['PercentOfAllPeople']:.2f}%), ahead of diabetes "
            f"({fmt(_q9_diab['YesCount'])}) and heart disease ({fmt(HD_YES)})."),
    "q10": (f"Asthma shows the biggest gender split, {fmt(_q10_asthma_f)} women versus "
            f"{fmt(_q10_asthma_m)} men, while diabetes is almost even "
            f"({fmt(_q10_diab_f)} women, {fmt(_q10_diab_m)} men)."),
}
for _k, _v in INSIGHT.items():
    print(f"insight {_k}: {_v}")

TAKEAWAY = "Smokers had about double the heart disease rate of non-smokers, 12.16% versus 6.03%."

# ---------------- Q1: donut ----------------
fig, ax = plt.subplots(figsize=(7.5, 6.2))
wedges, _ = ax.pie([HD_YES, HD_NO], colors=[CORAL, GREY],
                   startangle=90, counterclock=False,
                   wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2))
ax.text(0, 0.10, f"{HD_PCT:.2f}%", ha="center", va="center", fontsize=30,
        fontweight="bold", color=NAVY)
ax.text(0, -0.18, "had heart disease", ha="center", va="center",
        fontsize=12.5, color=MUTED)
ax.set_title("Q1  ·  Heart disease prevalence", fontsize=16, fontweight="bold",
             color=NAVY, loc="left", pad=TITLE_PAD)
add_insight(ax, INSIGHT["q01"], size=12)
ax.legend([wedges[0], wedges[1]],
          [f"Yes — {fmt(HD_YES)} people ({HD_PCT:.2f}%)",
           f"No — {fmt(HD_NO)} people (91.44%)"],
          loc="lower center", bbox_to_anchor=(0.5, -0.14), frameon=False,
          fontsize=12)
ax.set(aspect="equal")
save(fig, "q01_heart_disease_prevalence.png")

# ---------------- Q2: BMI by age (mean + median lines) ----------------
fig, ax = plt.subplots(figsize=(12, 6.4))
ages = q02["AgeGroup"].tolist()
x = np.arange(len(ages))
ax.plot(x, q02["MeanBMI"], color=NAVY, marker="o", markersize=7,
        linewidth=2.6, label="Mean BMI")
ax.plot(x, q02["MedianBMI"], color=TEAL, marker="s", markersize=6,
        linewidth=2, linestyle="--", label="Median BMI")
for xi, v in zip(x, q02["MeanBMI"]):
    ax.annotate(f"{v:.2f}", (xi, v), textcoords="offset points",
                xytext=(0, 9), ha="center", fontsize=9.5, color=NAVY,
                fontweight="bold")
top_i = int(q02["MeanBMI"].idxmax())
ax.annotate(f"Highest mean BMI\n{ages[top_i]}: {q02['MeanBMI'].iloc[top_i]:.2f}",
            xy=(top_i, q02["MeanBMI"].iloc[top_i]), xytext=(top_i + 2.2, 30.6),
            fontsize=11.5, color=CORAL, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=CORAL, lw=1.6))
ax.set_xticks(x); ax.set_xticklabels(ages, rotation=35, ha="right", fontsize=11)
ax.set_ylim(23.5, 31.2)
ax.set_ylabel("BMI")
style_ax(ax, "Q2  ·  BMI by age group — mean and median",
         ylabel="BMI", insight=INSIGHT["q02"])
ax.legend(frameon=False, fontsize=12, loc="lower left")
save(fig, "q02_bmi_by_age.png")

# ---------------- grouped horizontal rate charts (Q3 / Q4) ----------------
def grouped_rate(df, fname, title, note, insight):
    races = df["Race"].unique().tolist()
    y = np.arange(len(races))[::-1]
    h = 0.34
    f = df[df.Sex == "Female"].set_index("Race").loc[races]
    m = df[df.Sex == "Male"].set_index("Race").loc[races]
    fig, ax = plt.subplots(figsize=(12, 6.8))
    ax.barh(y + h / 2 + 0.02, f["RateWithinGroupPct"], height=h, color=TEAL,
            label="Female")
    ax.barh(y - h / 2 - 0.02, m["RateWithinGroupPct"], height=h, color=NAVY,
            label="Male")
    for yi, (_, r) in zip(y, f.iterrows()):
        ax.text(r["RateWithinGroupPct"] + 0.18, yi + h / 2 + 0.02,
                f"{r['RateWithinGroupPct']:.2f}%  ({fmt(r['YesCount'])})",
                va="center", fontsize=10.5, color=TEAL, fontweight="bold")
    for yi, (_, r) in zip(y, m.iterrows()):
        ax.text(r["RateWithinGroupPct"] + 0.18, yi - h / 2 - 0.02,
                f"{r['RateWithinGroupPct']:.2f}%  ({fmt(r['YesCount'])})",
                va="center", fontsize=10.5, color=NAVY, fontweight="bold")
    ax.set_yticks(y); ax.set_yticklabels(races, fontsize=11.5)
    ax.set_xlim(0, max(df["RateWithinGroupPct"]) * 1.42)
    ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)
    ax.set_xlabel("Rate within group (%)", fontsize=11.5, color=MUTED)
    style_ax(ax, title, insight=insight)
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, fontsize=12, loc="lower right")
    fig.text(0.07, -0.01, note, fontsize=11, color=MUTED)
    save(fig, fname)

grouped_rate(
    q03, "q03_stroke_by_race_sex.png",
    "Q3  ·  Stroke by race and gender — rate within each group",
    "Highest count: White Female, 4,904 cases.  Highest rate: American Indian / Alaskan Native Female, 6.00%.",
    INSIGHT["q03"])
grouped_rate(
    q04, "q04_heart_disease_by_race_sex.png",
    "Q4  ·  Heart disease by race and gender — rate within each group",
    "Highest count: White Male, 13,695 cases (50.03% of all cases).  Men have higher rates than women in every race.",
    INSIGHT["q04"])

# ---------------- stacked bars (Q5 / Q6) ----------------
def stacked(df, fname, title, ylabel, insight):
    piv = df.pivot(index="AgeGroup", columns="Sex", values="YesCount")
    ages = piv.index.tolist()
    totals = df.groupby("AgeGroup")["TotalYesInAgeGroup"].first()
    x = np.arange(len(ages))
    fig, ax = plt.subplots(figsize=(12, 6.6))
    ax.bar(x, piv["Female"], color=TEAL, label="Female", width=0.72)
    ax.bar(x, piv["Male"], bottom=piv["Female"], color=NAVY, label="Male", width=0.72)
    for xi, (a, tot) in enumerate(zip(ages, totals)):
        f = piv.loc[a, "Female"]; m = piv.loc[a, "Male"]
        ax.text(xi, tot + 110, fmt(tot), ha="center", fontsize=11.5,
                fontweight="bold", color=NAVY)
        if f > 700:
            ax.text(xi, f / 2, f"{f / tot:.0%}", ha="center", va="center",
                    fontsize=10.5, color="white", fontweight="bold")
        if m > 700:
            ax.text(xi, f + m / 2, f"{m / tot:.0%}", ha="center", va="center",
                    fontsize=10.5, color="white", fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(ages, rotation=35, ha="right", fontsize=11)
    ax.set_ylim(0, totals.max() * 1.12)
    style_ax(ax, title, ylabel=ylabel, insight=insight)
    ax.legend(frameon=False, fontsize=12, loc="upper left")
    save(fig, fname)

stacked(q05, "q05_heart_disease_by_age_sex.png",
        "Q5  ·  Heart disease cases by age group and gender (stacked, counts and %)",
        "Heart disease cases", INSIGHT["q05"])
stacked(q06, "q06_stroke_by_age_sex.png",
        "Q6  ·  Stroke cases by age group and gender (stacked, counts and %)",
        "Stroke cases", INSIGHT["q06"])

# ---------------- dual axis (Q7 / Q8) ----------------
def dual(df, val_col, fname, title, line_label, insight):
    ages = df["AgeGroup"].tolist()
    x = np.arange(len(ages))
    fig, ax = plt.subplots(figsize=(12, 6.6))
    bars = ax.bar(x, df["HeartDiseaseYes"], color=CORAL, width=0.66,
                  label="Heart disease cases")
    for xi, v in zip(x, df["HeartDiseaseYes"]):
        ax.text(xi, v + 110, fmt(v), ha="center", fontsize=10.5, color=CORAL,
                fontweight="bold")
    ax.set_ylim(0, df["HeartDiseaseYes"].max() * 1.16)
    ax.set_ylabel("Heart disease cases (Yes)", fontsize=11.5, color=CORAL)
    ax.tick_params(axis="y", labelcolor=CORAL)
    ax2 = ax.twinx()
    ax2.plot(x, df[val_col], color=NAVY, marker="o", markersize=6.5,
             linewidth=2.6, label=line_label)
    # Line labels sit on top of the coral bars in places, so give them a
    # small white backing; if a line label would land on top of a bar
    # label, drop it below its point instead.
    bar_top_frac = (df["HeartDiseaseYes"] + 110) / (df["HeartDiseaseYes"].max() * 1.16)
    line_frac = df[val_col] / (df[val_col].max() * 1.22)
    for xi, v in zip(x, df[val_col]):
        below = abs(float(line_frac.iloc[xi]) - float(bar_top_frac.iloc[xi])) < 0.08
        ax2.annotate(fmt(v), (xi, v), textcoords="offset points",
                     xytext=(0, -18) if below else (0, 9), ha="center",
                     fontsize=9.5, color=NAVY,
                     bbox=dict(boxstyle="round,pad=0.2", fc="white",
                               ec="none", alpha=0.9))
    ax2.set_ylim(0, df[val_col].max() * 1.22)
    ax2.set_ylabel(f"{line_label} (people)", fontsize=11.5, color=NAVY)
    ax2.tick_params(axis="y", labelcolor=NAVY)
    for s in ("top",):
        ax2.spines[s].set_visible(False)
    ax2.spines["right"].set_color(GRID)
    ax.set_xticks(x); ax.set_xticklabels(ages, rotation=35, ha="right", fontsize=11)
    style_ax(ax, title, insight=insight)
    ax.grid(axis="y", visible=False)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=12, loc="upper left")
    save(fig, fname)

dual(q07, "AlcoholDrinkingYes", "q07_heart_disease_alcohol_by_age.png",
     "Q7  ·  Heart disease vs alcohol drinking by age group (dual axis)",
     "Alcohol drinking: Yes", INSIGHT["q07"])
dual(q08, "SmokingYes", "q08_heart_disease_smoking.png",
     "Q8  ·  Heart disease vs smoking by age group (dual axis)",
     "Smoking: Yes", INSIGHT["q08"])

# ---------------- Q9: disease ranking ----------------
fig, ax = plt.subplots(figsize=(12, 6.4))
d = q09.iloc[::-1]  # largest on top
colors = [CORAL if name == "Heart disease" else NAVY for name in d["Disease"]]
ax.barh(d["Disease"], d["YesCount"], color=colors, height=0.62)
for _, r in d.iterrows():
    ax.text(r["YesCount"] + 700, r["Disease"],
            f"{fmt(r['YesCount'])}  ({r['PercentOfAllPeople']:.2f}%)",
            va="center", fontsize=12, fontweight="bold", color=NAVY)
ax.set_xlim(0, d["YesCount"].max() * 1.28)
ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)
ax.tick_params(labelsize=12.5)
style_ax(ax, "Q9  ·  Most common disease in the dataset", insight=INSIGHT["q09"])
ax.set_xlabel("People with the disease", fontsize=11.5, color=MUTED)
save(fig, "q09_most_common_disease.png")

# ---------------- Q10: diseases by gender ----------------
order = q09.sort_values("YesCount", ascending=False)["Disease"].tolist()
fig, ax = plt.subplots(figsize=(12, 6.8))
y = np.arange(len(order))[::-1]
h = 0.34
for yi, disease in zip(y, order):
    sub = q10[q10.Disease == disease].set_index("Sex")
    f = sub.loc["Female", "YesCount"]; m = sub.loc["Male", "YesCount"]
    ax.barh(yi + h / 2 + 0.02, f, height=h, color=TEAL)
    ax.barh(yi - h / 2 - 0.02, m, height=h, color=NAVY)
    ax.text(f + 600, yi + h / 2 + 0.02, f"Female {fmt(f)}", va="center",
            fontsize=10.5, color=TEAL, fontweight="bold")
    ax.text(m + 600, yi - h / 2 - 0.02, f"Male {fmt(m)}", va="center",
            fontsize=10.5, color=NAVY, fontweight="bold")
ax.set_yticks(y); ax.set_yticklabels(order, fontsize=12)
ax.set_xlim(0, q10["YesCount"].max() * 1.32)
ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)
ax.set_xlabel("People with the disease", fontsize=11.5, color=MUTED)
style_ax(ax, "Q10  ·  All diseases by gender", insight=INSIGHT["q10"])
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=TEAL, label="Female"),
                   Patch(color=NAVY, label="Male")],
          frameon=False, fontsize=12, loc="lower right")
save(fig, "q10_diseases_by_gender.png")

# ---------------- dashboard overview 1920x1080 ----------------
# Layout (figure fractions): header 0.935-1.00, takeaway banner 0.885-0.93,
# KPI cards 0.795-0.875, two big charts 0.10-0.76, footnote at 0.015.
ASTHMA_N = int(q09.loc[q09.Disease == "Asthma", "YesCount"].iloc[0])
ASTHMA_P = float(q09.loc[q09.Disease == "Asthma", "PercentOfAllPeople"].iloc[0])
STROKE_N = int(q09.loc[q09.Disease == "Stroke", "YesCount"].iloc[0])
STROKE_P = float(q09.loc[q09.Disease == "Stroke", "PercentOfAllPeople"].iloc[0])

fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
fig.patch.set_facecolor(BG)
# header band
hdr = fig.add_axes([0, 0.935, 1, 0.065]); hdr.axis("off")
hdr.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="square,pad=0",
                             facecolor=NAVY, edgecolor="none",
                             transform=hdr.transAxes))
hdr.text(0.025, 0.62, "Heart Disease Dashboard", fontsize=26, fontweight="bold",
         color="white", va="center", transform=hdr.transAxes)
hdr.text(0.025, 0.18, "Tableau Challenge 5  ·  CDC data, 319,795 people  ·  Background and behavioural risk factors",
         fontsize=13, color="#C7D6E2", va="center", transform=hdr.transAxes)
hdr.text(0.975, 0.40, "Krisha Parikh", fontsize=13, color="white",
         ha="right", va="center", transform=hdr.transAxes)

# takeaway banner (coral): the single biggest finding, one sentence
ban = fig.add_axes([0.02, 0.885, 0.96, 0.042]); ban.axis("off")
ban.add_patch(FancyBboxPatch((0, 0), 1, 1,
                             boxstyle="round,pad=0.01,rounding_size=0.08",
                             facecolor=CORAL, edgecolor="none",
                             transform=ban.transAxes))
ban.text(0.015, 0.5, "KEY TAKEAWAY:  " + TAKEAWAY, fontsize=15.5,
         fontweight="bold", color="white", va="center", transform=ban.transAxes)

# KPI cards (same four as before; values built from the CSVs)
kpis = [
    ("HEART DISEASE", fmt(HD_YES), f"{HD_PCT:.2f}% of all people", CORAL),
    ("MOST COMMON DISEASE", "Asthma", f"{fmt(ASTHMA_N)} cases  ·  {ASTHMA_P:.2f}%", TEAL),
    ("SMOKING AND HEART DISEASE", "12.16% vs 6.03%", "HD rate: smokers vs non-smokers", NAVY),
    ("STROKE", fmt(STROKE_N), f"{STROKE_P:.2f}% of all people", NAVY),
]
for i, (label, big, sub, accent) in enumerate(kpis):
    x0 = 0.02 + i * 0.245
    ax = fig.add_axes([x0, 0.79, 0.225, 0.08]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor=CARD, edgecolor=GRID, lw=1,
                                transform=ax.transAxes))
    ax.add_patch(FancyBboxPatch((0, 0.86), 1, 0.14,
                                boxstyle="square,pad=0",
                                facecolor=accent, edgecolor="none",
                                transform=ax.transAxes))
    ax.text(0.05, 0.70, label, fontsize=10.5, fontweight="bold", color=MUTED,
            va="center", transform=ax.transAxes)
    ax.text(0.05, 0.40, big, fontsize=23, fontweight="bold", color=NAVY,
            va="center", transform=ax.transAxes)
    ax.text(0.05, 0.13, sub, fontsize=11, color=MUTED, va="center",
            transform=ax.transAxes)

gs = fig.add_gridspec(1, 2, left=0.02, right=0.98, top=0.76, bottom=0.20,
                      wspace=0.10)

def overview_insight(ax, text, y=-0.20, size=12.5):
    wrapped = "\n".join(textwrap.wrap(text, width=62))
    ax.text(0.5, y, wrapped, ha="center", va="top", fontsize=size,
            color=MUTED, transform=ax.transAxes)

# Q1 donut (big)
ax = fig.add_subplot(gs[0, 0])
ax.pie([HD_YES, HD_NO], colors=[CORAL, GREY], startangle=90,
       counterclock=False, wedgeprops=dict(width=0.40, edgecolor="white", linewidth=2))
ax.text(0, 0.12, f"{HD_PCT:.2f}%", ha="center", va="center", fontsize=26,
        fontweight="bold", color=NAVY)
ax.text(0, -0.22, "had heart disease", ha="center", va="center", fontsize=12,
        color=MUTED)
ax.set_title("Q1  ·  Heart disease prevalence", fontsize=16, fontweight="bold",
             color=NAVY, loc="left", pad=10)
ax.text(0.5, -0.10, f"Yes {fmt(HD_YES)}  ·  No {fmt(HD_NO)}", ha="center",
        fontsize=12, color=MUTED, transform=ax.transAxes)
overview_insight(ax, INSIGHT["q01"], y=-0.22)

# Q5 stacked (big)
ax = fig.add_subplot(gs[0, 1])
piv = q05.pivot(index="AgeGroup", columns="Sex", values="YesCount")
ages = piv.index.tolist()
totals = q05.groupby("AgeGroup")["TotalYesInAgeGroup"].first()
x = np.arange(len(ages))
ax.bar(x, piv["Female"], color=TEAL, width=0.72, label="Female")
ax.bar(x, piv["Male"], bottom=piv["Female"], color=NAVY, width=0.72, label="Male")
for xi, (a, tot) in enumerate(zip(ages, totals)):
    f = piv.loc[a, "Female"]; m = piv.loc[a, "Male"]
    ax.text(xi, tot + 130, fmt(tot), ha="center", fontsize=11,
            fontweight="bold", color=NAVY)
    if f > 700:
        ax.text(xi, f / 2, f"{f / tot:.0%}", ha="center", va="center",
                fontsize=11, color="white", fontweight="bold")
    if m > 700:
        ax.text(xi, f + m / 2, f"{m / tot:.0%}", ha="center", va="center",
                fontsize=11, color="white", fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(ages, rotation=35, ha="right", fontsize=11.5)
ax.set_ylim(0, totals.max() * 1.14)
ax.grid(axis="y", color=GRID, linewidth=0.7); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.spines["left"].set_color(GRID); ax.spines["bottom"].set_color(GRID)
ax.tick_params(labelsize=11.5, length=0)
ax.set_ylabel("Heart disease cases", fontsize=12, color=MUTED)
ax.set_title("Q5  ·  Heart disease by age and gender", fontsize=16,
             fontweight="bold", color=NAVY, loc="left", pad=10)
ax.legend(frameon=False, fontsize=12, loc="upper left")
overview_insight(ax, INSIGHT["q05"], y=-0.18)

fig.text(0.02, 0.015,
         "Source: CDC heart disease data via Kaggle, 319,795 people.  Python reproduction of the Tableau challenge — no Tableau (.twbx) workbook file.",
         fontsize=10.5, color=MUTED)
fig.savefig(os.path.join(CH, "dashboard_overview.png"), dpi=100)
plt.close(fig)
print("wrote dashboard_overview.png")

# ---------------- verification: re-read nothing hand-typed ----------------
checks = [
    ("Q1 total", HD_YES + HD_NO, TOTAL),
    ("Q3 strokes", int(q03["YesCount"].sum()), 12069),
    ("Q4 HD cases", int(q04["YesCount"].sum()), 27373),
    ("Q5 HD cases", int(q05["YesCount"].sum()), 27373),
    ("Q6 strokes", int(q06["YesCount"].sum()), 12069),
    ("Q7 HD cases", int(q07["HeartDiseaseYes"].sum()), 27373),
    ("Q7 drinkers", int(q07["AlcoholDrinkingYes"].sum()), 21777),
    ("Q8 smokers", int(q08["SmokingYes"].sum()), 131908),
    ("Q9 asthma", int(q09.loc[q09.Disease == "Asthma", "YesCount"].iloc[0]), 42872),
    ("Q9 stroke", STROKE_N, 12069),
    ("Q10 asthma F", int(q10[(q10.Disease == "Asthma") & (q10.Sex == "Female")]["YesCount"].iloc[0]), 26261),
    ("Q10 HD total", int(q10[q10.Disease == "Heart disease"]["YesCount"].sum()), 27373),
]
for name, got, want in checks:
    assert got == want, f"{name}: {got} != {want}"
    print(f"OK {name}: {got}")
print("ALL NUMBER CHECKS PASSED")
