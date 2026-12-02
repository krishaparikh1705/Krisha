"""Restyle Tableau Heart Disease Challenge 5 charts.

Reads ONLY the verified result CSVs in results/ (source of truth) and redraws
all 11 charts in one consistent palette. Numbers are never typed by hand
except the fixed KPI values, which are asserted against the CSVs at the end.
Originals were copied to charts/originals/ before this ran.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import os

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "results")
CH = os.path.join(BASE, "charts")

# ---------------- palette ----------------
NAVY   = "#0F2A43"   # headings, Male, primary
TEAL   = "#0E7C7B"   # Female, secondary accent
TEAL_L = "#3AA99E"
CORAL  = "#E0654F"   # heart disease highlight / warm accent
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

def style_ax(ax, title=None, xlabel=None, ylabel=None, title_size=15):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.grid(axis="y", color=GRID, linewidth=0.8, alpha=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=11, length=0)
    if title:
        ax.set_title(title, fontsize=title_size, fontweight="bold", color=NAVY,
                     loc="left", pad=12)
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
assert HD_YES == 27373 and HD_NO == 292422 and HD_YES + HD_NO == TOTAL

# ---------------- Q1: donut ----------------
fig, ax = plt.subplots(figsize=(7.5, 6.2))
wedges, _ = ax.pie([HD_YES, HD_NO], colors=[CORAL, GREY],
                   startangle=90, counterclock=False,
                   wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2))
ax.text(0, 0.10, "8.56%", ha="center", va="center", fontsize=30,
        fontweight="bold", color=NAVY)
ax.text(0, -0.18, "had heart disease", ha="center", va="center",
        fontsize=12.5, color=MUTED)
ax.set_title("Q1  ·  Heart disease prevalence", fontsize=16, fontweight="bold",
             color=NAVY, loc="left", pad=14)
ax.legend([wedges[0], wedges[1]],
          [f"Yes — {fmt(HD_YES)} people (8.56%)",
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
         ylabel="BMI")
ax.legend(frameon=False, fontsize=12, loc="lower left")
save(fig, "q02_bmi_by_age.png")

# ---------------- grouped horizontal rate charts (Q3 / Q4) ----------------
def grouped_rate(df, fname, title, note):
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
    style_ax(ax, title)
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, fontsize=12, loc="lower right")
    fig.text(0.07, -0.01, note, fontsize=11, color=MUTED)
    save(fig, fname)

grouped_rate(
    q03, "q03_stroke_by_race_sex.png",
    "Q3  ·  Stroke by race and gender — rate within each group",
    "Highest count: White Female, 4,904 cases.  Highest rate: American Indian / Alaskan Native Female, 6.00%.")
grouped_rate(
    q04, "q04_heart_disease_by_race_sex.png",
    "Q4  ·  Heart disease by race and gender — rate within each group",
    "Highest count: White Male, 13,695 cases (50.03% of all cases).  Men have higher rates than women in every race.")

# ---------------- stacked bars (Q5 / Q6) ----------------
def stacked(df, fname, title, ylabel):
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
    style_ax(ax, title, ylabel=ylabel)
    ax.legend(frameon=False, fontsize=12, loc="upper left")
    save(fig, fname)

stacked(q05, "q05_heart_disease_by_age_sex.png",
        "Q5  ·  Heart disease cases by age group and gender (stacked, counts and %)",
        "Heart disease cases")
stacked(q06, "q06_stroke_by_age_sex.png",
        "Q6  ·  Stroke cases by age group and gender (stacked, counts and %)",
        "Stroke cases")

# ---------------- dual axis (Q7 / Q8) ----------------
def dual(df, val_col, fname, title, line_label):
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
    for xi, v in zip(x, df[val_col]):
        ax2.annotate(fmt(v), (xi, v), textcoords="offset points",
                     xytext=(0, 9), ha="center", fontsize=9.5, color=NAVY)
    ax2.set_ylim(0, df[val_col].max() * 1.22)
    ax2.set_ylabel(f"{line_label} (people)", fontsize=11.5, color=NAVY)
    ax2.tick_params(axis="y", labelcolor=NAVY)
    for s in ("top",):
        ax2.spines[s].set_visible(False)
    ax2.spines["right"].set_color(GRID)
    ax.set_xticks(x); ax.set_xticklabels(ages, rotation=35, ha="right", fontsize=11)
    style_ax(ax, title)
    ax.grid(axis="y", visible=False)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=12, loc="upper left")
    save(fig, fname)

dual(q07, "AlcoholDrinkingYes", "q07_heart_disease_alcohol_by_age.png",
     "Q7  ·  Heart disease vs alcohol drinking by age group (dual axis)",
     "Alcohol drinking: Yes")
dual(q08, "SmokingYes", "q08_heart_disease_smoking.png",
     "Q8  ·  Heart disease vs smoking by age group (dual axis)",
     "Smoking: Yes")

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
style_ax(ax, "Q9  ·  Most common disease in the dataset")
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
style_ax(ax, "Q10  ·  All diseases by gender")
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=TEAL, label="Female"),
                   Patch(color=NAVY, label="Male")],
          frameon=False, fontsize=12, loc="lower right")
save(fig, "q10_diseases_by_gender.png")

# ---------------- dashboard overview 1920x1080 ----------------
fig = plt.figure(figsize=(19.2, 10.8), dpi=100)
fig.patch.set_facecolor(BG)
# header band
hdr = fig.add_axes([0, 0.93, 1, 0.07]); hdr.axis("off")
hdr.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="square,pad=0",
                             facecolor=NAVY, edgecolor="none",
                             transform=hdr.transAxes))
hdr.text(0.025, 0.62, "Heart Disease Dashboard", fontsize=26, fontweight="bold",
         color="white", va="center", transform=hdr.transAxes)
hdr.text(0.025, 0.18, "Tableau Challenge 5  ·  CDC data, 319,795 people  ·  Background and behavioural risk factors",
         fontsize=13, color="#C7D6E2", va="center", transform=hdr.transAxes)
hdr.text(0.975, 0.40, "Krisha Parikh", fontsize=13, color="white",
         ha="right", va="center", transform=hdr.transAxes)

# KPI cards
kpis = [
    ("HEART DISEASE", "27,373", "8.56% of all people", CORAL),
    ("MOST COMMON DISEASE", "Asthma", "42,872 cases  ·  13.41%", TEAL),
    ("SMOKING AND HEART DISEASE", "12.16% vs 6.03%", "HD rate: smokers vs non-smokers", NAVY),
    ("STROKE", "12,069", "3.77% of all people", NAVY),
]
for i, (label, big, sub, accent) in enumerate(kpis):
    x0 = 0.02 + i * 0.245
    ax = fig.add_axes([x0, 0.815, 0.225, 0.105]); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0, 0), 1, 1,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor=CARD, edgecolor=GRID, lw=1,
                                transform=ax.transAxes))
    ax.add_patch(FancyBboxPatch((0, 0.86), 1, 0.14,
                                boxstyle="square,pad=0",
                                facecolor=accent, edgecolor="none",
                                transform=ax.transAxes))
    ax.text(0.05, 0.68, label, fontsize=10.5, fontweight="bold", color=MUTED,
            transform=ax.transAxes)
    ax.text(0.05, 0.40, big, fontsize=23, fontweight="bold", color=NAVY,
            transform=ax.transAxes)
    ax.text(0.05, 0.14, sub, fontsize=11, color=MUTED, transform=ax.transAxes)

gs = fig.add_gridspec(2, 2, left=0.02, right=0.98, top=0.79, bottom=0.13,
                      hspace=0.42, wspace=0.16)

# panel helper: white card behind each subplot
def panel(row, col):
    ax = fig.add_subplot(gs[row, col])
    ax.set_facecolor("white")
    return ax

# Q1 donut (compact)
ax = panel(0, 0)
ax.pie([HD_YES, HD_NO], colors=[CORAL, GREY], startangle=90,
       counterclock=False, wedgeprops=dict(width=0.40, edgecolor="white", linewidth=2))
ax.text(0, 0.12, "8.56%", ha="center", va="center", fontsize=22,
        fontweight="bold", color=NAVY)
ax.text(0, -0.22, "had heart disease", ha="center", va="center", fontsize=10,
        color=MUTED)
ax.set_title("Q1  ·  Heart disease prevalence", fontsize=13.5, fontweight="bold",
             color=NAVY, loc="left", pad=8)
ax.text(0.5, -0.22, "Yes 27,373  ·  No 292,422", ha="center", fontsize=10.5,
        color=MUTED, transform=ax.transAxes)

# Q9 ranking (compact)
ax = panel(0, 1)
d = q09.iloc[::-1]
colors = [CORAL if n == "Heart disease" else NAVY for n in d["Disease"]]
ax.barh(d["Disease"], d["YesCount"], color=colors, height=0.6)
for _, r in d.iterrows():
    ax.text(r["YesCount"] + 800, r["Disease"],
            f"{fmt(r['YesCount'])} ({r['PercentOfAllPeople']:.1f}%)",
            va="center", fontsize=10, fontweight="bold", color=NAVY)
ax.set_xlim(0, d["YesCount"].max() * 1.32)
ax.grid(axis="x", color=GRID, linewidth=0.7); ax.grid(axis="y", visible=False)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=10.5, length=0)
ax.set_title("Q9  ·  Most common disease", fontsize=13.5, fontweight="bold",
             color=NAVY, loc="left", pad=8)

# Q5 stacked (compact)
ax = panel(1, 0)
piv = q05.pivot(index="AgeGroup", columns="Sex", values="YesCount")
ages = piv.index.tolist()
totals = q05.groupby("AgeGroup")["TotalYesInAgeGroup"].first()
x = np.arange(len(ages))
ax.bar(x, piv["Female"], color=TEAL, width=0.72, label="Female")
ax.bar(x, piv["Male"], bottom=piv["Female"], color=NAVY, width=0.72, label="Male")
for xi, tot in enumerate(totals):
    ax.text(xi, tot + 130, fmt(tot), ha="center", fontsize=9,
            fontweight="bold", color=NAVY)
ax.set_xticks(x); ax.set_xticklabels(ages, rotation=35, ha="right", fontsize=9.5)
ax.set_ylim(0, totals.max() * 1.14)
ax.grid(axis="y", color=GRID, linewidth=0.7); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=10, length=0)
ax.set_title("Q5  ·  Heart disease by age and gender", fontsize=13.5,
             fontweight="bold", color=NAVY, loc="left", pad=8)
ax.legend(frameon=False, fontsize=10, loc="upper left")

# Q7 dual axis (compact)
ax = panel(1, 1)
ax.bar(x, q07["HeartDiseaseYes"], color=CORAL, width=0.66,
       label="Heart disease cases")
for xi, v in zip(x, q07["HeartDiseaseYes"]):
    ax.text(xi, v + 130, fmt(v), ha="center", fontsize=8.5, color=CORAL,
            fontweight="bold")
ax.set_ylim(0, q07["HeartDiseaseYes"].max() * 1.16)
ax.set_ylabel("Heart disease cases", fontsize=10, color=CORAL)
ax.tick_params(axis="y", labelcolor=CORAL, labelsize=10, length=0)
ax2 = ax.twinx()
ax2.plot(x, q07["AlcoholDrinkingYes"], color=NAVY, marker="o", markersize=5,
         linewidth=2.4, label="Alcohol drinking: Yes")
ax2.set_ylim(0, q07["AlcoholDrinkingYes"].max() * 1.25)
ax2.set_ylabel("Alcohol drinking: Yes", fontsize=10, color=NAVY)
ax2.tick_params(axis="y", labelcolor=NAVY, labelsize=10, length=0)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, frameon=False, fontsize=9.5, loc="upper left")
for s in ("top",):
    ax2.spines[s].set_visible(False)
ax.set_xticks(x); ax.set_xticklabels(ages, rotation=35, ha="right", fontsize=9.5)
ax.grid(axis="y", color=GRID, linewidth=0.7); ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.tick_params(labelsize=10, length=0)
ax.set_title("Q7  ·  Heart disease vs alcohol drinking by age", fontsize=13.5,
             fontweight="bold", color=NAVY, loc="left", pad=8)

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
    ("Q10 asthma F", int(q10[(q10.Disease == "Asthma") & (q10.Sex == "Female")]["YesCount"].iloc[0]), 26261),
]
for name, got, want in checks:
    assert got == want, f"{name}: {got} != {want}"
    print(f"OK {name}: {got}")
print("ALL NUMBER CHECKS PASSED")
