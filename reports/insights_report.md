# Business insights report

**Read first:** the data is synthetic. The findings show how to analyse and report; they say nothing about real hospitals. Currency is assumed to be USD.

## Summary
The raw file overstates admissions by 11.0% and net billing by 10.9%. After cleaning, segments are so alike that no tested difference survives correction. The action this supports is fixing data capture, not changing operations.

| KPI | Value |
|---|---|
| Admissions | 50,000 |
| Average length of stay | 15.50 days |
| Net billing | 1,277,784,576.87 |
| Average / median billing | 25,555.69 / 25,541.31 |
| Billing per inpatient day | 1,648.69 |
| Average / peak daily census | 424.3 / 500 (27 Oct 2019) |
| Emergency share | 32.78% |
| Stays over 23 days | 23.20% |

## 1. Duplicates distort headline figures
- **Evidence:** 55,500 rows reduce to 50,000.
- **Why it matters:** volume and billing reports would be overstated.
- **Possible explanation:** repeated loads or deliberate noise in the generator. Unknown.
- **Action:** enforce a unique admission ID and reconcile counts at each load.
- **To validate:** source-system logs and patient IDs.

## 2. Billing exceptions are rare but unexplained
- **Evidence:** 96 negative bills (0.19%), not concentrated by admission type (p = 0.66).
- **Action:** finance reviews the list; add reason codes.
- **To validate:** refund and adjustment ledger.

## 3. No meaningful segment differences
- **Evidence:** average billing runs from 25,413 to 25,651 across insurers and 25,235 (Cancer) to 25,784 (Obesity) across conditions. Stay runs from 15.39 to 15.60 days across admission types. All 11 tests have Holm-adjusted p above 0.05 and very small effect sizes.
- **Trap avoided:** admission type vs gender has raw p = 0.028, but 0.31 after adjustment and Cramér's V of 0.012.
- **Action:** do not allocate budget or staff by these segments on this evidence.

## 4. Volume and calendar patterns are flat
- **Evidence:** complete months range from 693 to 912 admissions (the low is February 2022); weekday shares are 14.13% to 14.38%.
- **Note:** compare admissions per day, because month lengths differ.

## 5. Census varies more than monthly volume suggests
- **Evidence:** average 424.3 patients, peak 500.
- **Limit:** there is no bed capacity field, so occupancy rate cannot be calculated.
- **Action:** capture staffed beds per hospital before using this for planning.

## 6. The data behaves like random generation (added in the 15 December 2026 update)
- **Evidence:** flat category shares (largest ÷ smallest group 1.00 to 1.03); daily admissions follow a Poisson curve (variance ÷ mean = 1.01); billing fails Benford's law and has no round amounts (.00 in 0.94% of bills vs 1.00% expected); machine-learning models score AUC 0.50 and R² near 0 on five targets; no cluster structure beyond a uniform cloud.
- **Why it matters:** these properties are the opposite of real hospital data, where age, condition and admission type shape stay and cost.
- **Action:** use this file to demonstrate method; do not draw operational conclusions from it.

## 7. What the data can rule out (equivalence and power)
- **Evidence:** 21 of 28 segment pairs are provably within ±3% (TOST, Holm-adjusted) and all 28 within ±3.75%; the data could detect real differences of about 2%.
- **Note:** equivalence depends on the margin, which is a business decision.

## 8. Stay length drives the census
- **Evidence:** Little's law (27.4 admissions a day × 15.5 days) predicts a census of 424.6 against 424.3 observed. Cutting every stay by one day lowers the average census by about 26 patients (6%).
- **Limit:** an arithmetic scenario, not a forecast; no capacity data.

## 9. Possible slight decline in volume (weak evidence)
- **Evidence:** the fitted trend is about −0.6% a year (p ≈ 0.05); STL trend strength is higher than in 97% of pure-noise series. Seasonality is not distinguishable from noise (8% of noise-only series look as seasonal). June (28.2 a day) versus February (26.9) has a nominal p of 0.04 but is a post-hoc extreme of 12 months.
- **Action:** do not act on this; recheck with real data.

See `Hospital_Admissions_Data_Quality_Report.pdf` for the charts and `notebooks/05_advanced_analysis.ipynb` for the code.
