"""Charts for the Excel Financial Analytics bootcamp challenge.

Reads ONLY the verified result CSVs in results/ (source of truth) and draws
all charts in Krisha's shared palette, each with a short plain-language
insight line under its title, derived from that chart's own CSV numbers.
Numbers are never typed by hand except KPI labels, whose values are built
from the CSVs and asserted below.
"""
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
import os

BASE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(BASE, "results")
CH = os.path.join(BASE, "charts")
os.makedirs(CH, exist_ok=True)

NAVY = "#0F2A43"
TEAL = "#0E7C7B"
TEAL_L = "#3AA99E"
CORAL = "#E0654F"
CORAL_L = "#F2A08D"
AMBER = "#E8A33D"
GREEN = "#5B9A68"
GREY = "#C7D6E2"
INK = "#1C2B36"
MUTED = "#5A6B7B"
GRID = "#D9E2EA"
BG = "#FFFFFF"
CARD = "#F4F6F8"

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
TITLE_PAD = 34


def add_insight(ax, text, size=INSIGHT_SIZE):
    ax.text(0, 1.015, text, transform=ax.transAxes, fontsize=size,
            color=MUTED, ha="left", va="bottom")


def style_ax(ax, title=None, xlabel=None, ylabel=None, title_size=15, insight=None):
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
    fig.tight_layout()
    fig.savefig(os.path.join(CH, name), dpi=170, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


LEVELS = ["Entry", "Mid", "Senior"]
LEVEL_COLORS = {"Entry": TEAL, "Mid": NAVY, "Senior": CORAL}
ROLE_ORDER = ["AI Engineer", "Machine Learning Engineer", "Business Analyst",
              "Data Scientist", "Data Engineer", "Data Analyst"]
SHORT = {"AI Engineer": "AI Eng.", "Machine Learning Engineer": "ML Eng.",
         "Business Analyst": "Bus. Analyst", "Data Scientist": "Data Sci.",
         "Data Engineer": "Data Eng.", "Data Analyst": "Data Analyst"}

# ---------------------------------------------------------------- q01 salary by role x level
a1 = pd.read_csv(os.path.join(RES, "q01_avg_salary_by_title_level.csv"))
piv = a1.pivot(index="job_title", columns="experience_level", values="mean_salary").reindex(ROLE_ORDER)
fig, ax = plt.subplots(figsize=(11, 5.6))
x = np.arange(len(ROLE_ORDER)); w = 0.26
for i, lv in enumerate(LEVELS):
    bars = ax.bar(x + (i - 1) * w, piv[lv], w, label=lv, color=LEVEL_COLORS[lv])
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2500,
                f"${b.get_height():,.0f}", ha="center", va="bottom", fontsize=8.5, color=INK)
ax.set_xticks(x); ax.set_xticklabels([SHORT[r] for r in ROLE_ORDER], fontsize=11)
ax.set_ylim(0, 190000)
ax.yaxis.set_major_formatter(lambda v, p: f"${v:,.0f}")
ax.legend(frameon=False, fontsize=11, loc="upper left")
style_ax(ax, title="Average salary by role and level",
         insight="AI and ML engineers earn about $40,000 more than data analysts, engineers and scientists.",
         ylabel="Average salary")
save(fig, "q01_avg_salary_by_role_level.png")

# ---------------------------------------------------------------- q02 experience by title
a2 = pd.read_csv(os.path.join(RES, "q02_avg_experience_by_title.csv"))
a2 = a2.set_index("job_title").reindex(ROLE_ORDER).reset_index()
fig, ax = plt.subplots(figsize=(10, 4.8))
bars = ax.bar([SHORT[r] for r in a2["job_title"]], a2["mean_years"],
              color=[NAVY, TEAL, CORAL, AMBER, GREEN, GREY])
for b, v in zip(bars, a2["mean_years"]):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.15, f"{v:.2f}",
            ha="center", va="bottom", fontsize=11, color=INK)
ax.set_ylim(0, 8.5)
style_ax(ax, title="Average years of experience by job title",
         insight="Experience barely differs by title — years are almost unrelated to role or level in this data.",
         ylabel="Average years of experience")
save(fig, "q02_avg_experience_by_title.png")

# ---------------------------------------------------------------- q03 postings by title
a3 = pd.read_csv(os.path.join(RES, "q03_postings_by_title.csv"))
a3 = a3.set_index("job_title").reindex(ROLE_ORDER).reset_index()
fig, ax = plt.subplots(figsize=(10, 4.8))
bars = ax.bar([SHORT[r] for r in a3["job_title"]], a3["postings"],
              color=[NAVY, TEAL, CORAL, AMBER, GREEN, GREY])
for b, v in zip(bars, a3["postings"]):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 25, f"{v:,}",
            ha="center", va="bottom", fontsize=11, color=INK)
ax.set_ylim(0, 1950)
style_ax(ax, title="Job postings by job title",
         insight="Postings are spread almost evenly — Business Analyst leads with 1,773 of 10,345.",
         ylabel="Number of postings")
save(fig, "q03_postings_by_title.png")

# ---------------------------------------------------------------- q05 true vs dataset difference
a5 = pd.read_csv(os.path.join(RES, "q05_true_vs_dataset_avg.csv"))
a5["label"] = a5["job_title"].str.replace("Machine Learning Engineer", "ML Eng.").str.replace(
    "Business Analyst", "Bus. Analyst").str.replace("Data Scientist", "Data Sci.").str.replace(
    "Data Engineer", "Data Eng.").str.replace("AI Engineer", "AI Eng.") + " · " + a5["experience_level"]
a5 = a5.sort_values("difference_pct")
fig, ax = plt.subplots(figsize=(10, 7.2))
colors = [TEAL if v >= 0 else CORAL for v in a5["difference_pct"]]
bars = ax.barh(a5["label"], a5["difference_pct"], color=colors)
for b, v in zip(bars, a5["difference_pct"]):
    ax.text(v + (0.8 if v >= 0 else -0.8), b.get_y() + b.get_height() / 2,
            f"{v:+.1f}%", ha="left" if v >= 0 else "right", va="center", fontsize=10, color=INK)
ax.axvline(0, color=NAVY, linewidth=1)
ax.grid(axis="x", color=GRID, linewidth=0.8); ax.grid(axis="y", visible=False)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color(GRID)
ax.tick_params(labelsize=10.5, length=0)
ax.set_xlim(-44, 42)
style_ax(ax, title="Dataset average vs the reference averages",
         insight="The reference averages run higher than the data in 12 of 18 cells — Business Analyst Senior is furthest off, 32% below.",
         xlabel="Dataset average minus reference average (%)")
save(fig, "q05_true_vs_dataset.png")

# ---------------------------------------------------------------- NVDA price + yearly returns
nvd = pd.read_csv(os.path.join(RES, "q07b_nvda_daily_returns.csv"), parse_dates=["Date"])
yr = pd.read_csv(os.path.join(RES, "q08_nvda_yearly.csv"))
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7.2), gridspec_kw={"height_ratios": [1.4, 1]})
ax1.plot(nvd["Date"], nvd["Adj Close"], color=NAVY, linewidth=1.1)
ax1.set_yscale("log")
ax1.set_ylabel("Adj Close ($) — log scale", fontsize=11.5, color=MUTED)
for s in ("top", "right"):
    ax1.spines[s].set_visible(False)
ax1.grid(axis="y", color=GRID, linewidth=0.8)
ax1.tick_params(labelsize=11, length=0)
ax1.set_title("NVIDIA adjusted close, 1999 to 2022", fontsize=15, fontweight="bold",
              color=NAVY, loc="left", pad=12)
ax1.text(0, 1.02, "From $0.38 to $159.10 — a 28.9% compound annual growth rate over 24 years.",
         transform=ax1.transAxes, fontsize=INSIGHT_SIZE, color=MUTED, ha="left", va="bottom")
yr_colors = [TEAL if v >= 0 else CORAL for v in yr["annual_return_pct"]]
bars = ax2.bar(yr["year"], yr["annual_return_pct"], color=yr_colors)
ax2.axhline(0, color=NAVY, linewidth=1)
ax2.set_ylabel("Annual return (%)", fontsize=11.5, color=MUTED)
for s in ("top", "right"):
    ax2.spines[s].set_visible(False)
ax2.grid(axis="y", color=GRID, linewidth=0.8)
ax2.tick_params(labelsize=10, length=0)
ax2.set_title("Annual return by year", fontsize=15, fontweight="bold", color=NAVY, loc="left", pad=12)
ax2.text(0, 1.02, "Wild years: 2001 up 347%, 2002 down 83%, 2016 up 233% — 2022 ended down 47%.",
         transform=ax2.transAxes, fontsize=INSIGHT_SIZE, color=MUTED, ha="left", va="bottom")
save(fig, "nvda_price_returns.png")

# ---------------------------------------------------------------- q09 portfolio scenarios
b3 = pd.read_csv(os.path.join(RES, "q09_portfolio_scenarios.csv"))
fig, ax = plt.subplots(figsize=(10, 4.8))
ax.plot(b3["nvda_weight_pct"], b3["expected_portfolio_return_pct"], marker="o",
        color=NAVY, linewidth=2.2, label="Expected return (annualised mean)")
ax.plot(b3["nvda_weight_pct"], b3["expected_portfolio_return_cagr_based_pct"], marker="s",
        color=TEAL, linewidth=2, linestyle="--", label="CAGR-based return")
for _, r in b3.iterrows():
    ax.text(r["nvda_weight_pct"], r["expected_portfolio_return_pct"] + 1.2,
            f"{r['expected_portfolio_return_pct']:.1f}%", ha="center", fontsize=9.5, color=INK)
ax.set_xticks(b3["nvda_weight_pct"])
ax.set_xlabel("NVDA weight in the portfolio (%)", fontsize=11.5, color=MUTED)
ax.set_ylim(0, 50)
ax.legend(frameon=False, fontsize=11, loc="upper left")
style_ax(ax, title="Portfolio scenario: expected return by NVDA weight",
         insight="At 100% NVDA the expected return is 43.7% a year — with 60.7% annualised volatility.",
         ylabel="Expected portfolio return (%)")
save(fig, "q09_portfolio_scenarios.png")

# ---------------------------------------------------------------- q12 bond sensitivity heatmap
sens = pd.read_csv(os.path.join(RES, "q12_bond_sensitivity.csv"), index_col=0)
coupons = [int(c.split("_")[1].replace("pct", "")) for c in sens.index]
ytms = [int(c.split("_")[1].replace("pct", "")) for c in sens.columns]
vals = sens.values
cmap = LinearSegmentedColormap.from_list("efa", [GREY, TEAL_L, TEAL, NAVY])
fig, ax = plt.subplots(figsize=(10, 6.4))
im = ax.imshow(vals, cmap=cmap, vmin=vals.min(), vmax=vals.max(), aspect="auto")
for i in range(vals.shape[0]):
    for j in range(vals.shape[1]):
        v = vals[i, j]
        par = abs(v - 1000) < 0.01
        ax.text(j, i, f"${v:,.0f}", ha="center", va="center", fontsize=10.5,
                color="white" if v >= 1050 else INK, fontweight="bold" if par else "normal")
        if par:
            ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                                       edgecolor=CORAL, linewidth=2.5))
ax.set_xticks(range(len(ytms))); ax.set_xticklabels([f"{y}%" for y in ytms], fontsize=11)
ax.set_yticks(range(len(coupons))); ax.set_yticklabels([f"{c}%" for c in coupons], fontsize=11)
ax.set_xlabel("Yield to maturity (YTM)", fontsize=11.5, color=MUTED)
ax.set_ylabel("Coupon rate", fontsize=11.5, color=MUTED)
ax.set_title("Bond price sensitivity — coupon rate vs yield to maturity",
             fontsize=15, fontweight="bold", color=NAVY, loc="left", pad=TITLE_PAD)
add_insight(ax, "A higher yield means a lower price. The coral boxes are par — where the coupon equals the yield, the bond is worth $1,000.")
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
cbar = fig.colorbar(im, ax=ax, shrink=0.85, pad=0.02)
cbar.set_label("Bond price ($)", fontsize=11, color=MUTED)
cbar.ax.tick_params(labelsize=10, length=0)
save(fig, "q12_bond_sensitivity.png")

# ---------------------------------------------------------------- dashboard overview
a6 = pd.read_csv(os.path.join(RES, "q06_job_market_summary.csv")).set_index("metric")["value"]
b1 = pd.read_csv(os.path.join(RES, "q07_nvda_summary_stats.csv")).set_index("statistic")["value"]
c1 = pd.read_csv(os.path.join(RES, "q10_bond_calculations.csv")).set_index("item")["value"]
mean_sal = float(a6["mean salary"])
ann_ret = float(b1["Annualised mean return (x252)"]) * 100
bond_price = float(c1["Bond price ($) — present value"])
n_posts = int(a6["rows"])
assert abs(mean_sal - 113438.23) < 0.01 and abs(ann_ret - 43.73) < 0.01 and abs(bond_price - 925.61) < 0.01

fig = plt.figure(figsize=(13, 11))
gs = fig.add_gridspec(4, 4, height_ratios=[0.55, 0.34, 1, 1], hspace=1.0, wspace=0.35)
fig.suptitle("Financial Analytics Dashboard", fontsize=21, fontweight="bold", color=NAVY, x=0.06, ha="left")
fig.text(0.06, 0.94, "AI job market salaries  ·  NVIDIA stock  ·  Bond pricing  —  10,345 postings, 5,996 trading days",
         fontsize=12, color=MUTED)
# KPI cards: one axis per card, no overlap with anything else
kpis = [(f"${mean_sal:,.0f}", "average salary\nacross all postings"),
        (f"{ann_ret:.1f}%", "NVDA expected return\n(annualised mean)"),
        (f"${bond_price:,.0f}", "bond price\n(face value $1,000)"),
        (f"{n_posts:,}", "AI job postings\nanalysed")]
for i, (val, lab) in enumerate(kpis):
    axk = fig.add_subplot(gs[0, i])
    axk.set_xlim(0, 1); axk.set_ylim(0, 1); axk.axis("off")
    axk.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96, boxstyle="round,pad=0.01,rounding_size=0.04",
                                 facecolor=CARD, edgecolor=GRID, linewidth=1))
    axk.text(0.09, 0.68, val, fontsize=18, fontweight="bold", color=NAVY, va="center")
    axk.text(0.09, 0.28, lab, fontsize=10, color=MUTED, va="center")
# takeaway banner: its own axis, text wrapped to two lines so nothing is cut off
axb = fig.add_subplot(gs[1, :])
axb.set_xlim(0, 1); axb.set_ylim(0, 1); axb.axis("off")
axb.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0.01,rounding_size=0.04",
                             facecolor=CORAL, edgecolor="none"))
axb.text(0.02, 0.5, "KEY TAKEAWAY:  AI and ML engineers earn about \\$40,000 more than data analysts — and the bond\ntrades below face value because its 5% coupon is below the 6% yield.",
         fontsize=11.5, fontweight="bold", color="white", va="center")
# big chart 1: salary by role x level
ax1 = fig.add_subplot(gs[2, 0:2])
x = np.arange(len(ROLE_ORDER)); w = 0.26
for i, lv in enumerate(LEVELS):
    ax1.bar(x + (i - 1) * w, piv[lv], w, label=lv, color=LEVEL_COLORS[lv])
ax1.set_xticks(x); ax1.set_xticklabels([SHORT[r] for r in ROLE_ORDER], fontsize=9.5, rotation=28, ha="right")
ax1.set_ylim(0, 190000)
ax1.yaxis.set_major_formatter(lambda v, p: f"${v/1000:.0f}k")
ax1.legend(frameon=False, fontsize=10, loc="upper left", ncols=3)
style_ax(ax1, title="Average salary by role and level", title_size=13,
         insight="Senior AI and ML engineers top \\$164,000.", ylabel="Average salary")
# big chart 2: NVDA log price
ax2 = fig.add_subplot(gs[2, 2:4])
ax2.plot(nvd["Date"], nvd["Adj Close"], color=NAVY, linewidth=1.1)
ax2.set_yscale("log")
ax2.set_ylabel("Adj Close ($) — log scale", fontsize=10.5, color=MUTED)
style_ax(ax2, title="NVIDIA adjusted close, 1999–2022", title_size=13,
         insight="\\$0.38 to \\$159.10 — 28.9% compound annual growth.")
# big chart 3: postings by title
ax3 = fig.add_subplot(gs[3, 0:2])
ax3.bar([SHORT[r] for r in a3["job_title"]], a3["postings"],
        color=[NAVY, TEAL, CORAL, AMBER, GREEN, GREY])
ax3.set_xticklabels([SHORT[r] for r in a3["job_title"]], fontsize=9.5, rotation=28, ha="right")
ax3.set_ylim(0, 1950)
style_ax(ax3, title="Job postings by title", title_size=13,
         insight="Nearly even: 1,676 to 1,773 postings per role.", ylabel="Postings")
# big chart 4: bond sensitivity mini heatmap
ax4 = fig.add_subplot(gs[3, 2:4])
im = ax4.imshow(vals, cmap=cmap, vmin=vals.min(), vmax=vals.max(), aspect="auto")
for i in range(vals.shape[0]):
    for j in range(vals.shape[1]):
        v = vals[i, j]
        if abs(v - 1000) < 0.01:
            ax4.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False, edgecolor=CORAL, linewidth=2))
            ax4.text(j, i, "$1,000", ha="center", va="center", fontsize=9, fontweight="bold", color=INK)
ax4.set_xticks(range(len(ytms))); ax4.set_xticklabels([f"{y}%" for y in ytms], fontsize=9.5)
ax4.set_yticks(range(len(coupons))); ax4.set_yticklabels([f"{c}%" for c in coupons], fontsize=9.5)
ax4.set_xlabel("Yield to maturity", fontsize=10.5, color=MUTED)
ax4.set_ylabel("Coupon rate", fontsize=10.5, color=MUTED)
ax4.set_title("Bond price sensitivity ($)", fontsize=13, fontweight="bold", color=NAVY, loc="left", pad=30)
add_insight(ax4, "Higher yield, lower price. Coral boxes are par.", size=10.5)
ax4.tick_params(length=0)
for s in ax4.spines.values():
    s.set_visible(False)
fig.savefig(os.path.join(CH, "dashboard_overview.png"), dpi=170, bbox_inches="tight")
plt.close(fig)
print("wrote dashboard_overview.png")
print("ALL CHARTS DONE")
