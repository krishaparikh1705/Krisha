"""
Excel Financial Analytics bootcamp challenge — analysis (Python reproduction).

Source: ~/workspace/user/files/Financial_Analytics_Challenge_v1.xlsx
(Challenge outline: Excel_Financial_Management_Financial_Analytics__v1.docx,
 TMU TRSM Bootcamps — Excel Financial Management: Financial Analytics.)

This is a PORTFOLIO showcase reproduction of the analysis, computed in
Python/pandas from the same datasets. It is NOT the graded Excel submission;
the graded submission is Krisha's own work in Excel.

Three parts:
  A. AI Job Market 2026 — salary analysis (average salary by job title and
     experience level, average years of experience by job title, count of
     postings by job title, sum of salary by job title and level, comparison
     against the 'True Average Salary per Role' reference values).
  B. NVIDIA Corporation — daily returns, summary statistics, portfolio
     scenario table (weights 10% to 100%).
  C. Bond Pricing & Duration — cash flows, present value, 2-input
     sensitivity table (coupon rate x YTM).

Assumptions (stated everywhere they matter):
  - NVIDIA daily returns use ADJUSTED CLOSE (split-adjusted), the standard
    for return calculations. Close is unadjusted and would misstate returns
    around splits.
  - Portfolio expected return uses the two-asset formula
    E[Rp] = (1-w) x Rf + w x annualised mean daily return of NVDA,
    annualised with 252 trading days. The risk-free rate Rf = 4.5% is read
    from the template itself (NVIDIA sheet, cell K15 "Risk-Free Rate");
    the template also gives a Market Return (Rm) of 10% in K25. The
    CAGR-based figure is shown as a cross-check in the README, not in the
    scenario table.
  - Bond coupon frequency: the template left it blank. SEMI-ANNUAL
    (2 payments per year, the market standard) is used and labelled.
  - Accrued interest follows the template's own formula:
    CouponPayment x (Frequency / 365 x days since Current Date). The
    template's Current Date is TODAY()-100, so the day count is 100.
"""

import numpy as np
import openpyxl
import pandas as pd
from pathlib import Path

SRC = Path.home() / "workspace/user/files/Financial_Analytics_Challenge_v1.xlsx"
OUT = Path(__file__).resolve().parent
RES = OUT / "results"
RES.mkdir(parents=True, exist_ok=True)

pd.set_option("display.width", 140)


def money(x):
    return f"${x:,.2f}"


# ------------------------------------------------------------------ A. AI Job Market
print("=" * 78)
print("A. AI JOB MARKET 2026")
print("=" * 78)
df = pd.read_excel(SRC, sheet_name="AI Job Market Trends 2026")
print(f"rows: {len(df):,} | columns: {len(df.columns)} | missing values: {int(df.isna().sum().sum())}")
print(f"job titles: {df['job_title'].nunique()} | experience levels: {df['experience_level'].nunique()}")
print(f"salary range: {money(df['salary'].min())} to {money(df['salary'].max())}")
print(f"overall mean salary: {money(df['salary'].mean())} | median: {money(df['salary'].median())}")
print(f"posting years in file: {sorted(df['job_posting_year'].unique())} (dataset is titled 2026)")
print(f"total job openings listed: {int(df['job_openings'].sum()):,} (mean {df['job_openings'].mean():.4f} per posting)")

# A1 — average salary by job title and experience level
g = df.groupby(["job_title", "experience_level"])["salary"]
a1 = pd.DataFrame({"mean_salary": g.mean().round(2), "median_salary": g.median().round(2),
                   "min_salary": g.min(), "max_salary": g.max(), "n": g.size()}).reset_index()
a1.to_csv(RES / "q01_avg_salary_by_title_level.csv", index=False)
print("\nA1 average salary by title x level (mean):")
print(a1.pivot(index="job_title", columns="experience_level", values="mean_salary").round(0))

# A2 — average years of experience by job title
a2 = df.groupby("job_title")["years_experience"].agg(["mean", "median", "min", "max", "count"]).round(2)
a2.columns = ["mean_years", "median_years", "min_years", "max_years", "n"]
a2 = a2.reset_index().sort_values("mean_years", ascending=False)
a2.to_csv(RES / "q02_avg_experience_by_title.csv", index=False)
print("\nA2 average years of experience by job title:")
print(a2.to_string(index=False))

# A3 — count of job postings by job title
a3 = df["job_title"].value_counts().rename_axis("job_title").reset_index(name="postings")
a3["share_pct"] = (a3["postings"] / len(df) * 100).round(2)
a3.to_csv(RES / "q03_postings_by_title.csv", index=False)
print("\nA3 postings by job title:")
print(a3.to_string(index=False))

# A4 — sum of salary by job title and experience level
a4 = df.groupby(["job_title", "experience_level"])["salary"].sum().round(0).reset_index()
a4.columns = ["job_title", "experience_level", "sum_salary"]
a4.to_csv(RES / "q04_sum_salary_by_title_level.csv", index=False)
print("\nA4 sum of salary by title x level:")
print(a4.pivot(index="job_title", columns="experience_level", values="sum_salary").round(0))
print(f"total salary across all postings: {money(df['salary'].sum())}")

# A5 — dataset average vs 'True Average Salary per Role' reference values
true = pd.read_excel(SRC, sheet_name="True Average Salary per Role")
true = true.dropna(subset=["Job Title"]).melt(id_vars="Job Title", var_name="experience_level",
                                              value_name="true_avg_salary")
merged = a1.merge(true, left_on=["job_title", "experience_level"],
                  right_on=["Job Title", "experience_level"], how="left").drop(columns=["Job Title"])
merged["difference"] = (merged["mean_salary"] - merged["true_avg_salary"]).round(2)
merged["difference_pct"] = (merged["difference"] / merged["true_avg_salary"] * 100).round(2)
overall_median = df["salary"].median()
merged["vs_overall_median"] = np.where(merged["mean_salary"] >= overall_median, "Over median", "Under median")
merged = merged[["job_title", "experience_level", "mean_salary", "true_avg_salary",
                 "difference", "difference_pct", "vs_overall_median", "n"]]
merged.to_csv(RES / "q05_true_vs_dataset_avg.csv", index=False)
print("\nA5 dataset mean vs 'True Average' reference (overall median "
      f"{money(overall_median)}):")
print(merged.to_string(index=False))

# A6 — overall summary
a6 = pd.DataFrame({
    "metric": ["rows", "distinct job titles", "distinct experience levels",
               "mean salary", "median salary", "min salary", "max salary",
               "mean years experience", "total job openings",
               "share of postings with high hiring urgency (%)"],
    "value": [len(df), df["job_title"].nunique(), df["experience_level"].nunique(),
              round(df["salary"].mean(), 2), df["salary"].median(), df["salary"].min(),
              df["salary"].max(), round(df["years_experience"].mean(), 2),
              int(df["job_openings"].sum()),
              round((df["hiring_urgency"] == "High").mean() * 100, 2)],
})
a6.to_csv(RES / "q06_job_market_summary.csv", index=False)

# Verification: one cell computed two ways (Business Analyst, Entry)
ba_entry = df[(df["job_title"] == "Business Analyst") & (df["experience_level"] == "Entry")]["salary"]
check = a1[(a1["job_title"] == "Business Analyst") & (a1["experience_level"] == "Entry")]["mean_salary"].iloc[0]
assert abs(ba_entry.mean() - check) < 0.01, "A1 verification failed"
print(f"\nVerified: Business Analyst / Entry mean {money(check)} matches a direct filter "
      f"({money(ba_entry.mean())}).")

# ------------------------------------------------------------------ B. NVIDIA
print("\n" + "=" * 78)
print("B. NVIDIA CORPORATION")
print("=" * 78)
nv = pd.read_excel(SRC, sheet_name="NVIDIA Corporation", usecols="A:H")
nv = nv.sort_values("Date").reset_index(drop=True)

# Template inputs on the NVIDIA sheet (read, not assumed):
# K15 "Risk-Free Rate" = 4.5%, K25 "Market Return (Rm)" = 10%.
_nv_wb = openpyxl.load_workbook(SRC, data_only=True, read_only=True)
_nv_sheet = _nv_wb["NVIDIA Corporation"]
RF = float(_nv_sheet["K15"].value)
RM = float(_nv_sheet["K25"].value)
print(f"template risk-free rate Rf (K15): {RF:.2%} | market return Rm (K25): {RM:.2%}")
assert abs(RF - 0.045) < 1e-9 and abs(RM - 0.10) < 1e-9, "template Rf/Rm values changed"
print(f"trading days: {len(nv):,} | {nv['Date'].min().date()} to {nv['Date'].max().date()}")
print(f"Daily Return column in template: {int(nv['Daily Return'].notna().sum())} of {len(nv)} filled (blank)")
print(f"Adj Close == Close on all rows? {(nv['Adj Close'] == nv['Close']).all()} "
      "(early rows differ: split-adjusted)")

nv["daily_return"] = nv["Adj Close"].pct_change()
ret = nv["daily_return"].dropna()
n_ret = len(ret)
mean_daily = ret.mean()
std_daily = ret.std(ddof=1)          # STDEV.S
var_daily = ret.var(ddof=1)          # VAR.S
ann_mean = mean_daily * 252
ann_vol = std_daily * np.sqrt(252)
cagr = (nv["Adj Close"].iloc[-1] / nv["Adj Close"].iloc[0]) ** (252 / len(nv)) - 1
# Calendar CAGR: same first-to-last move, but over the actual calendar span
# (22 Jan 1999 to 16 Nov 2022), not a 252-trading-day exponent.
_cal_years = (nv["Date"].iloc[-1] - nv["Date"].iloc[0]).days / 365.25
cagr_calendar = (nv["Adj Close"].iloc[-1] / nv["Adj Close"].iloc[0]) ** (1 / _cal_years) - 1
print(f"total trading days: {len(nv):,} | returns computed: {n_ret:,}")
print(f"mean daily return: {mean_daily:.6f} ({mean_daily*100:.4f}%)")
print(f"annualised mean return (x252): {ann_mean:.4f} ({ann_mean*100:.2f}%)")
print(f"CAGR first-to-last Adj Close (252-day exponent): {cagr:.4f} ({cagr*100:.2f}%)")
print(f"calendar CAGR first-to-last Adj Close: {cagr_calendar:.4f} ({cagr_calendar*100:.2f}%)")
print(f"std dev daily (STDEV.S): {std_daily:.6f} | variance (VAR.S): {var_daily:.6f}")
print(f"annualised volatility (std x sqrt252): {ann_vol:.4f} ({ann_vol*100:.2f}%)")
print(f"min daily return: {ret.min():.4f} on {nv.loc[ret.idxmin(), 'Date'].date()}")
print(f"max daily return: {ret.max():.4f} on {nv.loc[ret.idxmax(), 'Date'].date()}")
print(f"first Adj Close: {money(nv['Adj Close'].iloc[0])} | last Adj Close: "
      f"{money(nv['Adj Close'].iloc[-1])} | max Close: {money(nv['Close'].max())}")

# Check the two extreme return days against raw prices (split artefacts?)
for d in [ret.idxmin(), ret.idxmax()]:
    i = nv.index.get_loc(d) if not isinstance(d, (int, np.integer)) else d
    print(f"  around {nv.loc[d, 'Date'].date()}: prev Adj {nv.loc[d-1, 'Adj Close']:.4f} "
          f"-> Adj {nv.loc[d, 'Adj Close']:.4f}; prev Close {nv.loc[d-1, 'Close']:.4f} "
          f"-> Close {nv.loc[d, 'Close']:.4f}")

b1 = pd.DataFrame({
    "statistic": ["Total trading days", "Returns computed", "Mean daily return",
                  "Annualised mean return (x252)", "CAGR (first to last Adj Close, 252-day exponent)",
                  "Calendar CAGR (first to last Adj Close, actual calendar span)",
                  "Standard deviation of daily returns (STDEV.S)",
                  "Variance of daily returns (VAR.S)",
                  "Annualised volatility (std x sqrt(252))",
                  "Min daily return", "Date of min daily return",
                  "Max daily return", "Date of max daily return",
                  "First Adj Close", "Last Adj Close", "Max Close"],
    "value": [len(nv), n_ret, round(mean_daily, 6), round(ann_mean, 6), round(cagr, 6),
              round(cagr_calendar, 6), round(std_daily, 6), round(var_daily, 6), round(ann_vol, 6),
              round(ret.min(), 6), nv.loc[ret.idxmin(), "Date"].date().isoformat(),
              round(ret.max(), 6), nv.loc[ret.idxmax(), "Date"].date().isoformat(),
              round(nv["Adj Close"].iloc[0], 4), round(nv["Adj Close"].iloc[-1], 4),
              round(nv["Close"].max(), 2)],
})
b1.to_csv(RES / "q07_nvda_summary_stats.csv", index=False)

# Verification: std/var recomputed with numpy (ddof=1) and by hand from the mean
assert abs(np.std(ret, ddof=1) - std_daily) < 1e-12
assert abs(np.var(ret, ddof=1) - var_daily) < 1e-15
assert abs(((ret - mean_daily) ** 2).sum() / (n_ret - 1) - var_daily) < 1e-15
print("Verified: std/var match numpy and a manual sum-of-squares computation.")

# Yearly breakdown. annual_return_pct is the CALENDAR-year return: the last
# Adj Close of the year vs the last Adj Close of the previous year. 1999
# has no calendar-year return — the data starts 22 Jan 1999, a partial year.
nv["year"] = nv["Date"].dt.year
yearly = nv.groupby("year").agg(year_end_adj_close=("Adj Close", "last"),
                                year_start_adj_close=("Adj Close", "first"),
                                trading_days=("Adj Close", "size"),
                                mean_daily_return=("daily_return", "mean"),
                                std_daily_return=("daily_return", "std")).reset_index()
yearly["annual_return_pct"] = (yearly["year_end_adj_close"] / yearly["year_end_adj_close"].shift(1) - 1) * 100
yearly = yearly.round(4)
yearly.to_csv(RES / "q08_nvda_yearly.csv", index=False)
print("\nYearly NVDA (annual return %):")
print(yearly[["year", "trading_days", "annual_return_pct"]].to_string(index=False))

# Portfolio scenario table: two-asset formula E[Rp] = (1-w)*Rf + w*ann_mean,
# with Rf = 4.5% read from the template (NVIDIA sheet K15). The template's
# own scenario weights are 10/25/50/75/100; the table here uses 10% steps.
weights = np.arange(0.10, 1.0001, 0.10)
b3 = pd.DataFrame({
    "nvda_weight_pct": (weights * 100).round(0).astype(int),
    "risk_free_rate_pct": (RF * 100),
    "expected_portfolio_return_pct": (((1 - weights) * RF + weights * ann_mean) * 100).round(2),
    "expected_portfolio_return_cagr_based_pct": (weights * cagr * 100).round(2),
    "portfolio_annualised_volatility_pct": (weights * ann_vol * 100).round(2),
})
b3.to_csv(RES / "q09_portfolio_scenarios.csv", index=False)
print("\nPortfolio scenarios (E[Rp] = (1-w)*Rf + w*annualised mean NVDA return, "
      f"Rf = {RF:.2%} from template K15):")
print(b3.to_string(index=False))

# Save the full daily-return series for the charts / reproducibility
nv[["Date", "Close", "Adj Close", "daily_return"]].to_csv(RES / "q07b_nvda_daily_returns.csv", index=False)

# ------------------------------------------------------------------ C. Bond pricing
print("\n" + "=" * 78)
print("C. BOND PRICING & DURATION")
print("=" * 78)
FACE = 1000.0
COUPON_RATE = 0.05
YTM = 0.06
YEARS = 10
FREQ = 2  # SEMI-ANNUAL — template left this blank; market standard, labelled everywhere
print(f"inputs: face {money(FACE)}, coupon {COUPON_RATE:.0%}, YTM {YTM:.0%}, "
      f"{YEARS} years, frequency SEMI-ANNUAL ({FREQ}/year) — ASSUMED, template blank")

coupon_pmt = FACE * COUPON_RATE / FREQ
n_periods = int(YEARS * FREQ)
periodic_ytm = YTM / FREQ
print(f"coupon payment per period: {money(coupon_pmt)}")
print(f"total number of periods: {n_periods}")
print(f"periodic YTM: {periodic_ytm:.2%}")

# Period-by-period cash flows
periods = np.arange(1, n_periods + 1)
coupon = np.full(n_periods, coupon_pmt)
principal = np.where(periods == n_periods, FACE, 0.0)
total_cf = coupon + principal
pv_factor = 1 / (1 + periodic_ytm) ** periods
pv = total_cf * pv_factor
price_periods = pv.sum()

# Closed-form cross-check: coupon annuity + discounted principal
annuity_factor = (1 - (1 + periodic_ytm) ** -n_periods) / periodic_ytm
price_closed = coupon_pmt * annuity_factor + FACE * (1 + periodic_ytm) ** -n_periods
print(f"bond price (sum of discounted cash flows): {money(price_periods)}")
print(f"bond price (closed form): {money(price_closed)}")
assert abs(price_periods - price_closed) < 0.01, "Bond price cross-check failed"
print(f"cross-check difference: ${abs(price_periods - price_closed):.6f} — match")

price_pct_face = price_periods / FACE * 100
# Accrued interest, per the template's own formula:
#   = CouponPayment x (Frequency / 365 x DAYS(TODAY(), CurrentDate))
# Template Current Date = TODAY()-100, so the day count is 100.
days_since = 100
accrued = coupon_pmt * (FREQ / 365 * days_since)
total_coupons = coupon_pmt * n_periods
total_cash = total_coupons + FACE
gain_over_price = total_cash - price_periods
print(f"price as % of face value: {price_pct_face:.2f}%")
print(f"accrued interest (template formula, 100 days): {money(accrued)}")
print(f"total interest over life (coupon payments): {money(total_coupons)}")
print(f"total cash to investor (coupons + principal): {money(total_cash)}; "
      f"gain over price: {money(gain_over_price)}")

c1 = pd.DataFrame({
    "item": ["Face value ($)", "Coupon rate (annual)", "Yield to maturity (annual)",
             "Years to maturity", "Coupon frequency per year (ASSUMED semi-annual)",
             "Coupon payment per period ($)", "Total number of periods",
             "Periodic YTM (per period)", "Bond price ($) — present value",
             "Price as % of face value", "Accrued interest ($) — template formula, 100 days",
             "Total interest over life — coupon payments ($)",
             "Total cash to investor — coupons + principal ($)",
             "Gain over price ($)"],
    "value": [FACE, COUPON_RATE, YTM, YEARS, FREQ, round(coupon_pmt, 2), n_periods,
              round(periodic_ytm, 4), round(price_periods, 2), round(price_pct_face, 2),
              round(accrued, 2), round(total_coupons, 2), round(total_cash, 2),
              round(gain_over_price, 2)],
})
c1.to_csv(RES / "q10_bond_calculations.csv", index=False)

c2 = pd.DataFrame({"period": periods, "coupon_payment": coupon.round(2),
                   "principal_repayment": principal.round(2), "total_cash_flow": total_cf.round(2),
                   "pv_factor": pv_factor.round(6), "present_value": pv.round(2)})
c2.to_csv(RES / "q11_bond_cashflows.csv", index=False)
print("\nCash flow table (first 3 and last 2 periods):")
print(c2.head(3).to_string(index=False))
print(c2.tail(2).to_string(index=False))

# 2-input sensitivity: coupon rate 2%-8% (rows) x YTM 3%-9% (columns), semi-annual, 20 periods
coupons = np.arange(0.02, 0.0801, 0.01)
ytms = np.arange(0.03, 0.0901, 0.01)


def bond_price(face, c_rate, ytm, years, freq):
    n = int(years * freq)
    r = ytm / freq
    c = face * c_rate / freq
    return c * (1 - (1 + r) ** -n) / r + face * (1 + r) ** -n


sens = pd.DataFrame([[round(bond_price(FACE, c, y, YEARS, FREQ), 2) for y in ytms] for c in coupons],
                    index=[f"coupon_{int(round(c * 100))}pct" for c in coupons],
                    columns=[f"ytm_{int(round(y * 100))}pct" for y in ytms])
sens.to_csv(RES / "q12_bond_sensitivity.csv")
print("\nSensitivity — bond price ($) for coupon (rows) x YTM (columns):")
print(sens.to_string())
# Spot-check the base case inside the grid (coupon 5%, YTM 6%)
assert abs(sens.loc["coupon_5pct", "ytm_6pct"] - price_periods) < 0.01
# Spot-check par case: coupon == YTM should price at face
assert abs(bond_price(FACE, 0.06, 0.06, YEARS, FREQ) - FACE) < 0.01
print("Verified: grid base case matches the bond price; coupon == YTM prices at par ($1,000).")

print("\nAll results written to", RES)
