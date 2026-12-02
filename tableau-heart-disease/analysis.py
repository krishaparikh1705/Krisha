"""
Tableau Challenge 5: Heart Disease (CDC / Kaggle)
Python reproduction of the Tableau challenge.

Source data: Heart_2020_cleaned_0_hnff.csv
  CDC Behavioral Risk Factor Surveillance System data, via Kaggle
  "Personal Key Indicators of Heart Disease" (kamilpytlak).
  319,795 respondents, 18 columns, cleaned beforehand, no missing values.

What this script does:
  Loads the CSV, answers all 10 challenge questions with exact counts
  and proportions, writes one results CSV per question to results/,
  and draws the charts the outline asks for to charts/.

Run:  python3 analysis.py
  Expects the source CSV at ../user/files/Heart_2020_cleaned_0_hnff.csv
  relative to the home directory, or set HEART_CSV env var.
  Also works if the CSV is copied into this folder as Heart_2020_cleaned.csv.

Notes on definitions (so the numbers can be checked):
  - "Yes" means the respondent answered Yes to that question.
  - Diabetic has four answers: Yes, No, "No, borderline diabetes",
    "Yes (during pregnancy)". Q9/Q10 count strict "Yes" only, and the
    README notes the borderline / pregnancy counts separately.
  - Q2 BMI: both mean and median are reported. The headline answer uses
    the MEAN, which is Tableau's default AVG aggregation. The median
    gives a slightly different top group, and both are in the CSV.
  - Q3/Q4 "proportion": two proportions are given for every group:
    rate_within_group = Yes count / all people in that Race x Sex group,
    and share_of_all_cases = Yes count / all Yes cases in the whole data.
    The "highest number" answer is by count, as the question asks.
  - Q5/Q6 percentages: % of all heart-disease / stroke cases in that
    age group that are Male vs Female (the stacked-bar split).
  - Q7/Q8 dual-axis: bars = HeartDisease Yes count by age group;
    line (second axis) = AlcoholDrinking Yes count (Q7) / Smoking Yes
    count (Q8) by age group. This mirrors the Tableau calculated field
    that sums all "Yes" respondents (IF [AlcoholDrinking] = "Yes" THEN 1
    ELSE 0 END, summed).
"""

import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
CHARTS = BASE / "charts"
RESULTS.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

CSV_CANDIDATES = [
    Path(os.environ.get("HEART_CSV", "")) if os.environ.get("HEART_CSV") else None,
    BASE / "Heart_2020_cleaned.csv",
    BASE / "Heart_2020_cleaned_0_hnff.csv",
    Path.home() / "workspace/user/files/Heart_2020_cleaned_0_hnff.csv",
]
CSV = next((p for p in CSV_CANDIDATES if p and p.exists()), None)
assert CSV is not None, "Heart disease CSV not found. Set HEART_CSV or copy it next to analysis.py."

AGE_ORDER = ["18-24", "25-29", "30-34", "35-39", "40-44", "45-49", "50-54",
             "55-59", "60-64", "65-69", "70-74", "75-79", "80 or older"]
DISEASES = ["HeartDisease", "Stroke", "Diabetic", "Asthma", "KidneyDisease", "SkinCancer"]
DISEASE_LABELS = {"HeartDisease": "Heart disease", "Stroke": "Stroke",
                  "Diabetic": "Diabetes", "Asthma": "Asthma",
                  "KidneyDisease": "Kidney disease", "SkinCancer": "Skin cancer"}

# Tableau-style palette
BLUE = "#4E79A7"
TEAL = "#59A14F"
ORANGE = "#F28E2B"
RED = "#E15759"
GREY = "#767676"
LIGHT_BLUE = "#A0CBE8"
LIGHT_ORANGE = "#FFBE7D"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.titlesize": 13, "axes.titleweight": "bold",
    "axes.labelsize": 11, "axes.edgecolor": "#CCCCCC",
    "axes.grid": True, "grid.color": "#E5E5E5",
    "figure.facecolor": "white",
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(CHARTS / name, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  chart: charts/{name}")


def main():
    df = pd.read_csv(CSV)
    n = len(df)
    print(f"Loaded {n:,} rows, {len(df.columns)} columns from {CSV.name}")
    assert df.isna().sum().sum() == 0, "unexpected missing values"

    # ---------------------------------------------------------------- Q1
    hd_yes = int((df["HeartDisease"] == "Yes").sum())
    q1 = pd.DataFrame([{
        "HeartDisease": "Yes", "Count": hd_yes,
        "Proportion": round(hd_yes / n, 4), "Percent": round(100 * hd_yes / n, 2),
    }, {
        "HeartDisease": "No", "Count": n - hd_yes,
        "Proportion": round((n - hd_yes) / n, 4), "Percent": round(100 * (n - hd_yes) / n, 2),
    }])
    q1.to_csv(RESULTS / "q01_heart_disease_prevalence.csv", index=False)
    print(f"Q1: heart disease Yes = {hd_yes:,} ({100*hd_yes/n:.2f}%) of {n:,}")

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.bar(["No", "Yes"], [n - hd_yes, hd_yes], color=[LIGHT_BLUE, RED], width=0.55)
    for i, v in enumerate([n - hd_yes, hd_yes]):
        ax.text(i, v + 6000, f"{v:,}\n({100*v/n:.2f}%)", ha="center", fontweight="bold")
    ax.set_title("Q1: People with coronary heart disease")
    ax.set_ylabel("People")
    ax.set_ylim(0, 330000)
    save(fig, "q01_heart_disease_prevalence.png")

    # ---------------------------------------------------------------- Q2
    bmi = (df.groupby("AgeCategory")["BMI"]
             .agg(["mean", "median", "count"])
             .reindex(AGE_ORDER)
             .reset_index()
             .rename(columns={"AgeCategory": "AgeGroup", "mean": "MeanBMI",
                              "median": "MedianBMI", "count": "People"}))
    bmi["MeanBMI"] = bmi["MeanBMI"].round(2)
    bmi["MedianBMI"] = bmi["MedianBMI"].round(2)
    bmi.to_csv(RESULTS / "q02_bmi_by_age.csv", index=False)
    top_mean = bmi.loc[bmi["MeanBMI"].idxmax()]
    top_med = bmi.loc[bmi["MedianBMI"].idxmax()]
    print(f"Q2: highest mean BMI = {top_mean['AgeGroup']} ({top_mean['MeanBMI']}); "
          f"highest median BMI = {top_med['AgeGroup']} ({top_med['MedianBMI']})")

    fig, ax = plt.subplots(figsize=(10, 5.5))
    cols = [RED if a == top_mean["AgeGroup"] else BLUE for a in bmi["AgeGroup"]]
    ax.bar(bmi["AgeGroup"], bmi["MeanBMI"], color=cols)
    for i, v in enumerate(bmi["MeanBMI"]):
        ax.text(i, v + 0.4, f"{v:.2f}", ha="center", fontsize=9)
    ax.set_title("Q2: Mean BMI by age group (highest: 45-49)")
    ax.set_ylabel("Mean BMI")
    ax.set_ylim(0, 33)
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    save(fig, "q02_bmi_by_age.png")

    # ------------------------------------------------------- Q3 / Q4 helper
    def by_race_sex(col, out_name):
        rows = []
        total_yes = int((df[col] == "Yes").sum())
        for race in df["Race"].unique():
            for sex in ["Female", "Male"]:
                sub = df[(df["Race"] == race) & (df["Sex"] == sex)]
                yes = int((sub[col] == "Yes").sum())
                rows.append({"Race": race, "Sex": sex, "GroupTotal": len(sub),
                             "YesCount": yes,
                             "RateWithinGroupPct": round(100 * yes / len(sub), 2),
                             "ShareOfAllYesCasesPct": round(100 * yes / total_yes, 2)})
        g = pd.DataFrame(rows).sort_values(["Race", "Sex"]).reset_index(drop=True)
        g.to_csv(RESULTS / out_name, index=False)
        return g, total_yes

    # ---------------------------------------------------------------- Q3
    q3, stroke_total = by_race_sex("Stroke", "q03_stroke_by_race_sex.csv")
    top_stroke = q3.loc[q3["YesCount"].idxmax()]
    print(f"Q3: strokes = {stroke_total:,}; highest count = {top_stroke['Race']} "
          f"{top_stroke['Sex']} ({top_stroke['YesCount']:,}, "
          f"{top_stroke['RateWithinGroupPct']}% of that group)")

    piv3 = q3.pivot(index="Race", columns="Sex", values="YesCount")
    order3 = piv3.sum(axis=1).sort_values(ascending=False).index.tolist()
    piv3 = piv3.reindex(order3)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    x = np.arange(len(piv3))
    ax.bar(x - 0.2, piv3["Female"], 0.4, label="Female", color=LIGHT_BLUE)
    ax.bar(x + 0.2, piv3["Male"], 0.4, label="Male", color=BLUE)
    for i, race in enumerate(piv3.index):
        for j, sex in enumerate(["Female", "Male"]):
            v = piv3.loc[race, sex]
            ax.text(i + (-0.2 if sex == "Female" else 0.2), v + 120, f"{int(v):,}",
                    ha="center", fontsize=9)
    ax.set_xticks(x, piv3.index, rotation=20, ha="right")
    ax.set_title("Q3: Stroke cases by race and gender (count)")
    ax.set_ylabel("Stroke cases")
    ax.legend()
    save(fig, "q03_stroke_by_race_sex.png")

    # ---------------------------------------------------------------- Q4
    q4, hd_total = by_race_sex("HeartDisease", "q04_heart_disease_by_race_sex.csv")
    top_hd = q4.loc[q4["YesCount"].idxmax()]
    print(f"Q4: heart disease = {hd_total:,}; highest count = {top_hd['Race']} "
          f"{top_hd['Sex']} ({top_hd['YesCount']:,}, "
          f"{top_hd['RateWithinGroupPct']}% of that group)")
    # Male vs Female rate gap per race
    piv4r = q4.pivot(index="Race", columns="Sex", values="RateWithinGroupPct")
    piv4r["MaleMinusFemale_pp"] = (piv4r["Male"] - piv4r["Female"]).round(2)
    print("Q4 rate gap (Male minus Female, percentage points):\n",
          piv4r["MaleMinusFemale_pp"].to_string())

    piv4 = q4.pivot(index="Race", columns="Sex", values="YesCount")
    order4 = piv4.sum(axis=1).sort_values(ascending=False).index.tolist()
    piv4 = piv4.reindex(order4)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    x = np.arange(len(piv4))
    ax.bar(x - 0.2, piv4["Female"], 0.4, label="Female", color=LIGHT_ORANGE)
    ax.bar(x + 0.2, piv4["Male"], 0.4, label="Male", color=ORANGE)
    for i, race in enumerate(piv4.index):
        for j, sex in enumerate(["Female", "Male"]):
            v = piv4.loc[race, sex]
            ax.text(i + (-0.2 if sex == "Female" else 0.2), v + 250, f"{int(v):,}",
                    ha="center", fontsize=9)
    ax.set_xticks(x, piv4.index, rotation=20, ha="right")
    ax.set_title("Q4: Heart disease cases by race and gender (count)")
    ax.set_ylabel("Heart disease cases")
    ax.legend()
    save(fig, "q04_heart_disease_by_race_sex.png")

    # ------------------------------------------------------- Q5 / Q6 helper
    def by_age_sex(col, out_name):
        sub = df[df[col] == "Yes"]
        ct = pd.crosstab(sub["AgeCategory"], sub["Sex"]).reindex(AGE_ORDER).fillna(0).astype(int)
        rows = []
        for age in AGE_ORDER:
            tot = int(ct.loc[age].sum())
            for sex in ["Female", "Male"]:
                c = int(ct.loc[age, sex])
                rows.append({"AgeGroup": age, "Sex": sex, "YesCount": c,
                             "TotalYesInAgeGroup": tot,
                             "PctOfAgeGroupYes": round(100 * c / tot, 2) if tot else 0.0,
                             "PctOfAllYesCases": round(100 * c / len(sub), 2)})
        out = pd.DataFrame(rows)
        out.to_csv(RESULTS / out_name, index=False)
        return out, ct, len(sub)

    # ---------------------------------------------------------------- Q5
    q5, ct5, hd_n = by_age_sex("HeartDisease", "q05_heart_disease_by_age_sex.csv")
    top5 = q5.loc[q5["YesCount"].idxmax()]
    print(f"Q5: most heart disease = {top5['AgeGroup']} {top5['Sex']} "
          f"({top5['YesCount']:,}, {top5['PctOfAllYesCases']}% of all cases)")

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(AGE_ORDER, ct5["Female"], label="Female", color=LIGHT_BLUE)
    ax.bar(AGE_ORDER, ct5["Male"], bottom=ct5["Female"], label="Male", color=BLUE)
    for i, age in enumerate(AGE_ORDER):
        tot = int(ct5.loc[age].sum())
        ax.text(i, tot + 60, f"{tot:,}", ha="center", fontsize=8, fontweight="bold")
        f, m = int(ct5.loc[age, "Female"]), int(ct5.loc[age, "Male"])
        if f > 400:
            ax.text(i, f / 2, f"{100*f/tot:.0f}%", ha="center", va="center", fontsize=8, color="white")
        if m > 400:
            ax.text(i, f + m / 2, f"{100*m/tot:.0f}%", ha="center", va="center", fontsize=8, color="white")
    ax.set_title("Q5: Heart disease cases by age group and gender (stacked, counts and %)")
    ax.set_ylabel("Heart disease cases")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    ax.legend()
    save(fig, "q05_heart_disease_by_age_sex.png")

    # ---------------------------------------------------------------- Q6
    q6, ct6, st_n = by_age_sex("Stroke", "q06_stroke_by_age_sex.csv")
    top6 = q6.loc[q6["YesCount"].idxmax()]
    print(f"Q6: most strokes = {top6['AgeGroup']} {top6['Sex']} "
          f"({top6['YesCount']:,}, {top6['PctOfAllYesCases']}% of all stroke cases)")

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(AGE_ORDER, ct6["Female"], label="Female", color=LIGHT_ORANGE)
    ax.bar(AGE_ORDER, ct6["Male"], bottom=ct6["Female"], label="Male", color=ORANGE)
    for i, age in enumerate(AGE_ORDER):
        tot = int(ct6.loc[age].sum())
        ax.text(i, tot + 25, f"{tot:,}", ha="center", fontsize=8, fontweight="bold")
    ax.set_title("Q6: Stroke cases by age group and gender (stacked)")
    ax.set_ylabel("Stroke cases")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
    ax.legend()
    save(fig, "q06_stroke_by_age_sex.png")

    # ------------------------------------------------------- Q7 / Q8 helper
    def dual_axis(flag_col, flag_label, axis_label, out_name, chart_name, title):
        rows = []
        for age in AGE_ORDER:
            sub = df[df["AgeCategory"] == age]
            rows.append({
                "AgeGroup": age,
                "People": len(sub),
                "HeartDiseaseYes": int((sub["HeartDisease"] == "Yes").sum()),
                "HeartDiseaseRatePct": round(100 * (sub["HeartDisease"] == "Yes").mean(), 2),
                f"{flag_label}Yes": int((sub[flag_col] == "Yes").sum()),
                f"{flag_label}YesRatePct": round(100 * (sub[flag_col] == "Yes").mean(), 2),
            })
        out = pd.DataFrame(rows)
        out.to_csv(RESULTS / out_name, index=False)

        fig, ax1 = plt.subplots(figsize=(11, 6))
        ax1.bar(AGE_ORDER, out["HeartDiseaseYes"], color=RED, alpha=0.85,
                label="Heart disease: Yes")
        ax1.set_ylabel("Heart disease cases (Yes)", color=RED)
        ax1.tick_params(axis="y", labelcolor=RED)
        for i, v in enumerate(out["HeartDiseaseYes"]):
            ax1.text(i, v + 120, f"{int(v):,}", ha="center", fontsize=8, color=RED)
        ax2 = ax1.twinx()
        ax2.plot(AGE_ORDER, out[f"{flag_label}Yes"], color=BLUE, marker="o",
                 linewidth=2, label=f"{flag_label}: Yes")
        ax2.set_ylabel(axis_label, color=BLUE)
        ax2.tick_params(axis="y", labelcolor=BLUE)
        ax1.set_title(title)
        plt.setp(ax1.get_xticklabels(), rotation=35, ha="right")
        ax1.grid(False)
        save(fig, chart_name)
        return out

    # ---------------------------------------------------------------- Q7
    q7 = dual_axis("AlcoholDrinking", "AlcoholDrinking", "Alcohol drinking: Yes",
                   "q07_heart_disease_alcohol_by_age.csv",
                   "q07_heart_disease_alcohol_by_age.png",
                   "Q7: Heart disease vs alcohol drinking by age group (dual axis)")
    print(f"Q7: alcohol Yes overall = {int((df['AlcoholDrinking']=='Yes').sum()):,} "
          f"({100*(df['AlcoholDrinking']=='Yes').mean():.2f}%); "
          f"HD rate among drinkers = "
          f"{100*df[df['AlcoholDrinking']=='Yes']['HeartDisease'].eq('Yes').mean():.2f}% vs "
          f"{100*df[df['AlcoholDrinking']=='No']['HeartDisease'].eq('Yes').mean():.2f}% among non-drinkers")

    # ---------------------------------------------------------------- Q8
    q8 = dual_axis("Smoking", "Smoking", "Smoking: Yes",
                   "q08_heart_disease_smoking.csv",
                   "q08_heart_disease_smoking.png",
                   "Q8: Heart disease vs smoking by age group (dual axis)")
    print(f"Q8: smokers = {int((df['Smoking']=='Yes').sum()):,} "
          f"({100*(df['Smoking']=='Yes').mean():.2f}%); "
          f"HD rate among smokers = "
          f"{100*df[df['Smoking']=='Yes']['HeartDisease'].eq('Yes').mean():.2f}% vs "
          f"{100*df[df['Smoking']=='No']['HeartDisease'].eq('Yes').mean():.2f}% among non-smokers")

    # ---------------------------------------------------------------- Q9
    q9_rows = []
    for d in DISEASES:
        c = int((df[d] == "Yes").sum())
        q9_rows.append({"Disease": DISEASE_LABELS[d], "Column": d, "YesCount": c,
                        "PercentOfAllPeople": round(100 * c / n, 2)})
    q9 = pd.DataFrame(q9_rows).sort_values("YesCount", ascending=False).reset_index(drop=True)
    q9["Rank"] = q9.index + 1
    q9 = q9[["Rank", "Disease", "Column", "YesCount", "PercentOfAllPeople"]]
    q9.to_csv(RESULTS / "q09_most_common_disease.csv", index=False)
    print("Q9 ranking:\n", q9.to_string(index=False))
    print(f"Diabetic extra: borderline = {int((df['Diabetic']=='No, borderline diabetes').sum()):,}, "
          f"Yes (during pregnancy) = {int((df['Diabetic']=='Yes (during pregnancy)').sum()):,}")

    fig, ax = plt.subplots(figsize=(10, 5.5))
    order = q9.sort_values("YesCount")
    ax.barh(order["Disease"], order["YesCount"], color=BLUE)
    for i, v in enumerate(order["YesCount"]):
        ax.text(v + 800, i, f"{int(v):,} ({100*v/n:.2f}%)", va="center", fontweight="bold")
    ax.set_title("Q9: Most common disease (Yes count)")
    ax.set_xlabel("People answering Yes")
    ax.set_xlim(0, 50000)
    save(fig, "q09_most_common_disease.png")

    # --------------------------------------------------------------- Q10
    q10_rows = []
    for d in DISEASES:
        for sex in ["Female", "Male"]:
            c = int(((df[d] == "Yes") & (df["Sex"] == sex)).sum())
            q10_rows.append({"Disease": DISEASE_LABELS[d], "Column": d, "Sex": sex,
                             "YesCount": c,
                             "PercentOfDiseaseCases": round(
                                 100 * c / int((df[d] == "Yes").sum()), 2)})
    q10 = pd.DataFrame(q10_rows)
    q10.to_csv(RESULTS / "q10_diseases_by_gender.csv", index=False)

    piv10 = q10.pivot(index="Disease", columns="Sex", values="YesCount")
    piv10 = piv10.reindex(q9["Disease"])
    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(piv10))
    ax.bar(x - 0.2, piv10["Female"], 0.4, label="Female", color=LIGHT_BLUE)
    ax.bar(x + 0.2, piv10["Male"], 0.4, label="Male", color=BLUE)
    for i, dis in enumerate(piv10.index):
        for j, sex in enumerate(["Female", "Male"]):
            v = piv10.loc[dis, sex]
            ax.text(i + (-0.2 if sex == "Female" else 0.2), v + 700, f"{int(v):,}",
                    ha="center", fontsize=9)
    ax.set_xticks(x, piv10.index, rotation=20, ha="right")
    ax.set_title("Q10: All diseases by gender (Yes count)")
    ax.set_ylabel("People answering Yes")
    ax.legend()
    save(fig, "q10_diseases_by_gender.png")

    # ------------------------------------------- Dashboard overview image
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    fig.suptitle("Heart Disease Dashboard: Overview (CDC, 319,795 people)",
                 fontsize=15, fontweight="bold")
    axes[0, 0].bar(["No", "Yes"], [n - hd_yes, hd_yes], color=[LIGHT_BLUE, RED])
    axes[0, 0].set_title("Q1: Heart disease")
    axes[0, 0].text(1, hd_yes + 8000, f"{hd_yes:,} ({100*hd_yes/n:.2f}%)",
                    ha="center", fontweight="bold")
    axes[0, 0].set_ylim(0, 330000)
    o9 = q9.sort_values("YesCount")
    axes[0, 1].barh(o9["Disease"], o9["YesCount"], color=BLUE)
    axes[0, 1].set_title("Q9: Most common disease")
    axes[1, 0].bar(AGE_ORDER, ct5["Female"], label="Female", color=LIGHT_BLUE)
    axes[1, 0].bar(AGE_ORDER, ct5["Male"], bottom=ct5["Female"], label="Male", color=BLUE)
    axes[1, 0].set_title("Q5: Heart disease by age and gender")
    plt.setp(axes[1, 0].get_xticklabels(), rotation=35, ha="right", fontsize=8)
    axes[1, 0].legend(fontsize=8)
    axes[1, 1].bar(AGE_ORDER, q7["HeartDiseaseYes"], color=RED, alpha=0.85)
    axes[1, 1].set_title("Q7: Heart disease cases by age group")
    plt.setp(axes[1, 1].get_xticklabels(), rotation=35, ha="right", fontsize=8)
    save(fig, "dashboard_overview.png")

    print("\nDone. Results in results/, charts in charts/")
    for p in sorted(RESULTS.glob("*.csv")):
        print(f"  {p.name}: {len(pd.read_csv(p))} rows")


if __name__ == "__main__":
    main()
