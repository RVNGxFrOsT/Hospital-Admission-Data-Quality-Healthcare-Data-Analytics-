"""Build reports/Hospital_Admissions_Data_Quality_Report.pdf from the saved outputs of notebooks 00-05.
Usage:  python python/build_report.py     (run the notebooks and python/report_figures.py first)"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from report_lib import *
from reportlab.lib.units import mm
from cleaning import load_raw, clean, kpis, clean_hospital
from analysis_utils import dq_checks

OUT = ROOT / "reports" / "Hospital_Admissions_Data_Quality_Report.pdf"
R = ROOT / "reports"
raw = load_raw(); d, audit = clean(raw); K = json.loads((R / "kpis.json").read_text())["kpis"]
tests = pd.read_csv(R / "statistical_tests.csv"); sens = pd.read_csv(R / "sensitivity.csv", index_col=0)
boot = pd.read_csv(R / "advanced_bootstrap_kpis.csv"); eq = pd.read_csv(R / "advanced_equivalence.csv"); auc = pd.read_csv(R / "advanced_model_auc.csv")
r2 = pd.read_csv(R / "advanced_model_r2.csv"); scen = pd.read_csv(R / "advanced_scenarios.csv"); fcb = pd.read_csv(R / "advanced_forecast_backtest.csv", index_col=0)
rec = pd.read_csv(R / "sql_python_reconciliation.csv"); dq = dq_checks(raw, d)
n = lambda x: f"{x:,.0f}"

# ---- facts recomputed from the data ----------------------------------------------------------------------------------
key = [c for c in raw.columns if c != "Age"]
z = raw.drop_duplicates().drop_duplicates(key).copy(); z["name_l"] = z.Name.str.lower().str.strip(); z["hosp"] = clean_hospital(z.Hospital)
scan = [("All columns except age and billing", int(z.duplicated([c for c in key if c != "Billing Amount"]).sum())),
        ("Doctor + hospital + admission date + room", int(z.duplicated(["Doctor", "hosp", "Date of Admission", "Room Number"]).sum())),
        ("Case-insensitive name + admission date", int(z.duplicated(["name_l", "Date of Admission"]).sum())),
        ("Case-insensitive name + admission + discharge date", int(z.duplicated(["name_l", "Date of Admission", "Discharge Date"]).sum()))]
rr = raw.reset_index(); rr["pos"] = rr["index"] / (len(rr) - 1) * 100
ex = rr.duplicated(subset=list(raw.columns), keep="first"); xr = rr[~ex]; cp = xr.duplicated(subset=key, keep="first")
pos_copy = (xr.pos[cp] >= 90).mean() * 100; pos_exact = (rr.pos[ex] >= 90).mean() * 100
under18_total = int((raw.Age < 18).sum()); under18_clean = int((d.age < 18).sum())
infl_rows = (len(raw) / len(d) - 1) * 100; infl_bill = (raw["Billing Amount"].sum() / d.billing_amount.sum() - 1) * 100
score_raw, score_clean = dq.raw.mean(), dq.clean.mean()
hospital_once = (d.hospital.value_counts() == 1).mean() * 100; hosp_distinct = d.hospital.nunique()
cond = d.groupby("medical_condition").billing_amount.mean(); ins = d.groupby("insurance_provider").billing_amount.mean()
sig_raw = int((tests.p_value < .05).sum()); sig_holm = int((tests.p_holm < .05).sum())
eq_n = int(eq.equivalent.sum())
from scipy import stats as _st
ks_p = _st.kstest(tests.p_value, "uniform").pvalue
raw_dist = raw.nunique()

# ---- cover -----------------------------------------------------------------------------------------------------------
def cover(c, doc):
    c.saveState(); c.setFillColor(NAVY); c.rect(0, PAGE_H - 150 * mm, PAGE_W, 150 * mm, stroke=0, fill=1)
    c.setFillColor(AMBER); c.rect(0, PAGE_H - 153 * mm, PAGE_W, 3 * mm, stroke=0, fill=1)
    c.setFillColor(SKY); c.setFont("Body-B", 11); c.drawString(M_L, PAGE_H - 30 * mm, "DATA QUALITY · ANALYTICS · SQL · MODELLING")
    c.setFillColor(colors.white); c.setFont("Body-B", 40)
    c.drawString(M_L, PAGE_H - 62 * mm, "Hospital Admissions"); c.drawString(M_L, PAGE_H - 77 * mm, "Data Quality &")
    c.drawString(M_L, PAGE_H - 92 * mm, "Analytics Report")
    c.setFont("Body", 15); c.setFillColor(colors.HexColor("#D6E6F2"))
    c.drawString(M_L, PAGE_H - 108 * mm, "From a 55,500-row extract to 50,000 trustworthy admissions,")
    c.drawString(M_L, PAGE_H - 115 * mm, "and an honest account of what the data can and cannot say.")
    c.setFont("Body", 10.5); c.setFillColor(SKY)
    c.setFont("Body-B", 13); c.setFillColor(colors.white); c.drawString(M_L, PAGE_H - 129 * mm, "Prepared by Uday Arora")
    c.setFont("Body", 10.5); c.setFillColor(SKY)
    c.drawString(M_L, PAGE_H - 136 * mm, "Version 2.0  ·  15 December 2026  ·  Project: hospital-admissions-data-quality")
    # stat tiles
    tiles = [("50,000", "clean admissions", "from 55,500 raw rows"), (f"{score_raw:.0f}% → {score_clean:.2f}%", "data quality score", "ten checks, raw vs clean"),
             (f"{K['avg_daily_census']:.0f}", "average daily census", f"peak {K['peak_daily_census']} patients"), (f"{sig_holm} of {len(tests)}", "segment tests significant", "after Holm adjustment")]
    tw = (CW - 3 * 4 * mm) / 4; y0 = PAGE_H - 190 * mm
    for i, (big, lab, sub) in enumerate(tiles):
        x = M_L + i * (tw + 4 * mm); c.setFillColor(PALE); c.rect(x, y0, tw, 28 * mm, stroke=0, fill=1); c.setFillColor([TEAL, CORAL, NAVY, AMBER][i]); c.rect(x, y0 + 28 * mm - 1.6 * mm, tw, 1.6 * mm, stroke=0, fill=1)
        c.setFillColor(NAVY); c.setFont("Body-B", 14.5 if len(big) > 10 else (17 if len(big) > 6 else 22)); c.drawString(x + 3.5 * mm, y0 + 15.5 * mm, big)
        c.setFillColor(INK); c.setFont("Body-B", 9.5); c.drawString(x + 3.5 * mm, y0 + 9.5 * mm, lab); c.setFillColor(SLATE); c.setFont("Body", 8.5); c.drawString(x + 3.5 * mm, y0 + 5 * mm, sub)
    c.setFillColor(SLATE); c.setFont("Body-I", 9.5)
    c.drawString(M_L, 38 * mm, "Synthetic data: no real patients or hospitals. Findings demonstrate method, not clinical truth.")
    c.drawString(M_L, 33 * mm, "Data: Healthcare Dataset by Prasad Patil (Kaggle), licence CC0 1.0 public domain, checked 16 December 2026.")
    c.drawString(M_L, 28 * mm, "Developed by Uday Arora with the assistance of Claude, an AI assistant by Anthropic (see Appendix D).")
    c.restoreState()

story = [NextPageTemplate("Body"), PageBreak()]
# ---- contents ----------------------------------------------------------------------------------------------------------
story += [H1("Contents"), Rule(), make_toc(), Spacer(1, 10)]
story += [callout("How to read this report", "Each section opens with the question it answers, then shows charts with a one-line reading. Section 8 collects conclusions and recommendations; Section 9 lists limitations. "
                  "Numbers in this report are produced by the notebooks in the <b>notebooks</b> folder and saved to <b>reports</b>, so every figure can be traced to code.")]

# ---- executive summary -------------------------------------------------------------------------------------------------
story += section("Executive summary", "The file looks complete, but as delivered it overstates admissions by 11%. After cleaning, the data is internally consistent, yet it behaves like randomly generated data and cannot support any operational decision.")
story += [kpi_cards([("50,000", "Clean admissions", f"{n(len(raw) - len(d))} surplus rows removed (+{infl_rows:.1f}% in raw)"), (f"{K['avg_los']:.2f} days", "Average length of stay", f"95% CI {boot.ci_low[0]:.2f} to {boot.ci_high[0]:.2f}"),
                     (f"{n(K['avg_billing'])}", "Average billing per admission", f"median {n(K['median_billing'])}; currency assumed USD"), (f"{K['avg_daily_census']:.0f}", "Average daily census", f"peak {K['peak_daily_census']}; no bed capacity to compare"),
                     (f"{K['emergency_share_pct']:.1f}%", "Emergency admissions", f"abnormal tests {K['abnormal_share_pct']:.1f}%"), (f"{K['negative_billing_rate_pct']:.2f}%", "Negative bills (96)", "flagged and kept, not changed")]), Spacer(1, 8)]
story.append(figure("81_executive_dashboard", "Executive dashboard: six views of the project's main results.", "The cleaning changed the counts a lot; nothing after cleaning shows a meaningful pattern."))
story += [H2("Key findings")] + bullets([
    f"<b>Duplicates inflate the raw file.</b> {n(audit['r1_exact_duplicates'])} exact copies and {n(audit['r2_age_conflict_duplicates'])} age-only copies sit in the last 10% of the file. Raw admissions are {infl_rows:.1f}% too high and raw billing {infl_bill:.1f}% too high.",
    f"<b>Quality score rose from {score_raw:.1f}% to {score_clean:.2f}%</b> across ten checks. The remaining gap is the 96 negative bills, which are flagged rather than altered.",
    f"<b>No segment difference matters.</b> None of {len(tests)} tests is significant after Holm adjustment (smallest adjusted p = {tests.p_holm.min():.2f}); every effect is under 13% of a conventional \"small\" effect. {eq_n} of 28 segment pairs are provably equivalent within ±3%.",
    "<b>Models find no signal.</b> Logistic regression and gradient boosting score AUC ≈ 0.50 (a coin flip) on long stay, abnormal test and emergency admission; R² is ≈ 0 for billing and stay.",
    "<b>The data looks simulated.</b> Flat distributions, daily counts that follow a Poisson curve, billing that fails Benford's law and has no round amounts, and no cluster structure all point the same way.",
    "<b>SQL and Python agree exactly.</b> The SQL rebuild reproduces all 50,000 cleaned rows with zero differences across 17 columns, and all ten KPIs."])
story += [Spacer(1, 4), callout("Recommendation", "Use the cleaned data to demonstrate method and to report admissions, stay and billing as <b>ratios and averages</b> (these barely depend on the duplicate assumption). "
        "Do <b>not</b> rank insurers, conditions, hospitals or doctors, and do not size capacity from this file. Section 8 lists what the data owner should add (IDs, bed capacity, an explanation of negative bills).", CORAL, colors.HexColor("#FBEDEF"))]

# ---- 1 background -----------------------------------------------------------------------------------------------------
story += section("1  Background and scope", "What was asked, what data was used, and how the work is organised.")
story += [H2("1.1  Purpose"), P("A hospital operations team receives a 55,500-row extract of admissions. Before anyone uses it, three questions need answers: <b>Can the data be trusted?</b> "
        "<b>What does it say about volume, stay, billing and workload?</b> <b>What decisions can it support?</b> This project answers them with a repeatable pipeline in Python and SQL, with every cleaning rule documented, tested and reconciled."),
    H2("1.2  Data"), P(f"One CSV file, 15 columns, {n(len(raw))} rows, one row per recorded admission between May 2019 and May 2024. The columns match a public synthetic healthcare dataset; no real patients or hospitals are involved. "
        "The source is <i>Healthcare Dataset</i> by Prasad Patil on Kaggle (CC0 1.0 public domain), described by its author as generated with Python's Faker library. "
        "The file has no definitions, so every column meaning in this report is <b>inferred</b> from names and values. It has no patient, admission, doctor or hospital identifiers."),
    H2("1.3  Approach"), figure("80_project_workflow", "Project workflow: six notebooks feed the report, presentation and Power BI model.", width=CW),
    P("The raw file is never edited. Cleaning is applied in code (<b>python/cleaning.py</b>) and repeated independently in SQL, and a test suite plus a row-by-row Python-versus-SQL comparison check the two agree."),
    H2("1.4  Where to find each part")]
story.append(table([["Report section", "Notebook", "Main techniques"],
    ["2  Data understanding", "00_data_understanding", "profiling, cardinality, coverage, key analysis, question-support matrix"],
    ["3  Data quality and cleaning", "01_data_quality_cleaning", "duplicate forensics, hidden-duplicate scan, scorecard, decision log"],
    ["4  Exploratory analysis", "02_eda", "calendar heatmap, census, ECDF, violin, pyramid, hexbin, bubble, long-tail charts"],
    ["5  SQL analysis", "04_sql_analysis", "window functions, calendar table, gaps-and-islands, Python-vs-SQL reconciliation"],
    ["6  Statistical testing", "03_statistics", "Kruskal-Wallis, chi-square, Spearman, Holm correction, effect sizes"],
    ["7  Advanced analysis", "05_advanced_analysis", "bootstrap, equivalence tests, power, machine learning, time series, Little's law, forensics"]], [48, 50, 72]))

# ---- 2 data understanding ---------------------------------------------------------------------------------------------
story += section("2  Data understanding", "What is in the file before anything is changed.")
story += [H2("2.1  File anatomy")]
story.append(table([["Property", "Value"], ["File", "healthcare_dataset.csv (Windows line endings, valid UTF-8)"], ["Rows / columns", f"{n(len(raw))} / {raw.shape[1]} ({n(raw.size)} cells)"],
    ["Grain", "one row per recorded admission"], ["Missing values", "0 (and no blank strings)"], ["Period covered", "8 May 2019 to 7 May 2024 (first and last months partial)"],
    ["Identifiers present", "none for patient, admission, doctor or hospital; patient names are scrambled text"]], [45, 125], bold_first_col=True))
story += [Spacer(1, 6), H2("2.2  Columns and their inferred meaning")]
inv = [("Name", "Identifier", "Patient name, scrambled capitalisation", "dropped in cleaning"), ("Age", "Demographic", "Age in years", "13 to 89 raw"), ("Gender", "Demographic", "Recorded gender", "two values"),
       ("Blood Type", "Clinical", "ABO/Rh group", "eight values"), ("Medical Condition", "Clinical", "Condition for the admission", "six values"), ("Date of Admission", "Temporal", "Admission date", "text M/D/YYYY"),
       ("Doctor", "Administrative", "Attending doctor name", "no ID; nearly all unique"), ("Hospital", "Administrative", "Hospital name, free text", "stray commas, \"and\""), ("Insurance Provider", "Financial", "Insurer", "five values"),
       ("Billing Amount", "Financial", "Amount billed", "negatives present"), ("Room Number", "Administrative", "Room number", "not a capacity measure"), ("Admission Type", "Administrative", "Emergency, Urgent or Elective", "three values"),
       ("Discharge Date", "Temporal", "Discharge date", "text M/D/YYYY"), ("Medication", "Clinical", "Medication recorded", "five values; no dose"), ("Test Results", "Clinical", "Normal, Abnormal or Inconclusive", "which test not stated")]
story.append(table([["Column", "Role", "Meaning (inferred)", "Distinct", "Note"]] + [[c, r, m, n(raw_dist[c]), nt] for c, r, m, nt in inv], [34, 26, 50, 16, 44], ["L", "L", "L", "R", "L"], bold_first_col=True))
story += [Spacer(1, 8), figure("10_column_roles_cardinality", "Column roles and the number of distinct values in each column (log scale).", "Seven low-cardinality columns are good for segmentation; doctor, hospital and name cannot be ranked without an ID."),
    figure("11_categorical_profile", "Category shares for the seven categorical columns, with the ratio of the largest to the smallest group in the last panel.", "Every category is split almost perfectly evenly (ratios 1.00 to 1.03). Real hospital data is rarely this flat."),
    figure("12_numeric_profile", "Histograms of age, billing, length of stay and room number with mean and median.", "All four are close to uniform rather than bell-shaped (excess kurtosis near −1.2), another sign of generated data."),
    figure("13_time_coverage", "Raw rows per admission year; hatched bars are partial years.", "Five full years plus two partial ones, so monthly and yearly comparisons use complete periods only."),
    H2("2.3  What can this data answer?")]
sup = [["Business question", "Supported?", "Reason or limit"], ["How many admissions per month or weekday?", "Yes", "after deduplication; first and last months partial"], ["Average length of stay?", "Yes", "discharge minus admission; no same-day stays"],
       ["How many patients are in hospital each day?", "Yes", "census from admission and discharge dates"], ["What does an admission bill on average?", "Yes", "currency assumed; negatives unexplained"], ["Which condition or insurer costs most?", "Partly", "differences are tiny; tested in Sections 6 and 7"],
       ["Is bed occupancy high?", "No", "no bed capacity field"], ["Which hospital or doctor performs best?", "No", "no hospital/doctor ID, no outcome measure"], ["How many readmissions are there?", "No", "no patient ID"], ["Do treatments work?", "No", "no outcome, dose or follow-up"], ["Can duplicates be proven?", "No", "only inferred; no admission ID"]]
t = table(sup, [72, 22, 76], ["L", "C", "L"], keep=False)
t.setStyle(TableStyle([("TEXTCOLOR", (1, 1), (1, -1), INK)] + [("BACKGROUND", (1, i), (1, i), {"Yes": colors.HexColor("#D6EFE9"), "Partly": colors.HexColor("#FBE9C8"), "No": colors.HexColor("#F6D5DA")}[sup[i][1]]) for i in range(1, len(sup))]))
story += [t]

# ---- 3 cleaning -------------------------------------------------------------------------------------------------------
story += section("3  Data quality and cleaning", "Problem, evidence, decision and validation for each issue. The raw file is never modified.")
story += [H2("3.1  Cleaning rules")]
story.append(table([["Rule", "Issue found", "Rows affected", "Decision"],
    ["R1", "Exact duplicate rows", n(audit["r1_exact_duplicates"]), "Remove"], ["R2", "Same record with a different age (1 to 5 years apart)", n(audit["r2_age_conflict_duplicates"]), "Keep the first row, flag the group (assumption)"],
    ["R3", "Dates stored as text", "all", "Convert to dates; derive length of stay"], ["R4", "Hospital names with stray commas or \"and\"", n(audit["r4_hospital_names_fixed"]), "Trim only; never reorder words"],
    ["R5", "Patient names, scrambled capitalisation", "all", "Drop (data minimisation)"], ["R6", "Negative billing amounts", n(audit["negative_bills"]), "Keep and flag; do not delete or change sign"]], [14, 74, 24, 58], ["L", "L", "R", "L"], bold_first_col=True))
story += [Spacer(1, 6), figure("24_cleaning_waterfall", "Row waterfall from the raw file to the cleaned admissions.", f"The raw file overstates admissions by {infl_rows:.1f}% and billing by {infl_bill:.1f}%."),
    H2("3.2  Are the age-only copies really duplicates?"),
    P("Without an admission ID this cannot be proven, so the assumption is tested with three pieces of evidence."), ]
story += bullets([f"<b>Position.</b> {pos_copy:.0f}% of the age-only copies and {pos_exact:.0f}% of the exact copies are in the last 10% of the file, while the originals are spread evenly. That pattern looks like an appended block, not independent patients.",
    f"<b>Age gap.</b> Copies differ from their originals by 1 to 5 years, never by zero, which looks like injected noise rather than a real re-admission.",
    f"<b>Under-18 ages.</b> The raw file has {under18_total} rows aged under 18; every one is a later copy. Keeping the first row leaves {under18_clean} under-18 rows."])
story += [figure("20_duplicate_forensics", "Left: file position of originals, age-conflict copies and exact copies. Right: age difference between each copy and its original.", "All copies are appended at the end of the file with a small age change."),
    H3("Hidden-duplicate scan"), P("Broader and fuzzier matching rules were tried on the cleaned set to see whether any duplicates were missed.")]
story.append(table([["Matching rule", "Extra duplicate rows found"]] + [[a, str(b)] for a, b in scan], [120, 50], ["L", "R"]))
story += [Spacer(1, 4), P(f"Rules on every column except age and billing, or on doctor, hospital, date and room, find <b>no</b> further repeats. Matching on name and admission date alone finds {scan[2][1]} pairs and only {scan[3][1]} also shares a discharge date. "
    "With about 50,000 scrambled names this is most likely chance, so those records are kept and noted as a small residual risk that a patient ID would settle."),
    figure("21_hospital_text_defects", "Formatting defects in hospital names and how many characters cleaning removes.", f"{audit['r4_hospital_names_fixed']:,} names are tidied. Even then {hospital_once:.0f}% of the {n(hosp_distinct)} distinct names appear once, so hospital-level analysis is not meaningful."),
    figure("22_negative_bills", "Distribution of the 96 negative bills and their rate by admission type and insurer.", "Negative bills are rare (0.19%) and evenly spread; their meaning (refund, adjustment or error) is unknown, so they are flagged, not changed."),
    figure("23_outlier_boxplots", "Box plots of age, billing and length of stay (IQR rule).", "There are no statistical outliers; the negative bills are caught by the business-rule check instead."),
    H2("3.3  Data quality scorecard"), P("Ten checks are scored as the share of rows (or cells) that pass. Dimensions: completeness, uniqueness, validity, consistency, privacy and accuracy.")]
sc_rows = [["Dimension", "Check", "Raw (%)", "Clean (%)"]] + [[r.dimension, r.check, f"{r.raw:.2f}", f"{r.clean:.2f}"] for r in dq.itertuples()] + [["<b>Overall</b>", "<b>Average of ten checks</b>", f"<b>{score_raw:.2f}</b>", f"<b>{score_clean:.2f}</b>"]]
story += [table(sc_rows, [28, 90, 26, 26], ["L", "L", "R", "R"]), Spacer(1, 8),
    figure("25_quality_scorecard", "Pass rate for each check, raw versus clean.", "Cleaning lifts the score by about 24 points. Billing is the one check that does not reach 100%, by design.")]
story += [H2("3.4  Decision log")]
story.append(table([["Issue", "Decision", "Alternative not chosen", "Risk"],
    ["Exact copies (534)", "Remove", "Keep: double counts", "none material"], ["Age-only copies (4,966)", "Keep first, flag", "Drop both rows: loses real events. Average ages: invents values", "counts depend on the assumption"],
    ["Negative bills (96)", "Keep, flag", "Delete or flip sign: changes totals without evidence", "net billing slightly understated if errors"], ["Hospital text", "Trim only", "Reorder words: guessing", "names stay fragmented"],
    ["Patient names", "Drop", "Title-case: unnecessary", "none"], ["Outliers", "None needed", "Cap or winsorise: no basis", "none"]], [38, 28, 70, 34], bold_first_col=True))

# ---- 4 EDA ------------------------------------------------------------------------------------------------------------
story += section("4  Exploratory analysis", "Volume, workload, stay, billing and relationships, using the 50,000 cleaned admissions.")
story += [H2("4.1  Headline KPIs")]
story.append(table([["Measure", "Value", "Note"], ["Admissions", n(K["admissions"]), "after deduplication"], ["Average length of stay", f"{K['avg_los']:.2f} days", "discharge date minus admission date"], ["Net billing", n(K["net_billing"]), "includes the 96 negative bills"],
    ["Average / median billing", f"{n(K['avg_billing'])} / {n(K['median_billing'])}", "currency assumed USD"], ["Billing per inpatient day", n(K["billing_per_day"]), "net billing ÷ total stay days"], ["Average / peak daily census", f"{K['avg_daily_census']:.1f} / {K['peak_daily_census']}", "first 30 days excluded as warm-up"],
    ["Emergency share", f"{K['emergency_share_pct']:.1f}%", "of admissions"], ["Abnormal test share", f"{K['abnormal_share_pct']:.1f}%", "of admissions"], ["Long stays (> 23 days)", f"{K['long_stay_share_pct']:.1f}%", "threshold is the 77th percentile"], ["Negative billing rate", f"{K['negative_billing_rate_pct']:.2f}%", "96 bills"]], [58, 42, 70], ["L", "R", "L"], bold_first_col=True))
story += [Spacer(1, 6), H2("4.2  Time patterns"),
    figure("01_deduplication", "Rows before and after removing duplicates.", f"The raw count overstates admissions by {infl_rows:.0f}%."),
    figure("02_monthly_admissions_per_day", "Monthly admissions per day (complete months) with a 6-month rolling average.", "Volume is essentially flat at about 27 a day; a slight drift of about −0.6% a year is borderline (Section 7)."),
    figure("30_calendar_heatmap", "Admissions per day by year and month; dashes mark partial or missing months.", "Every month looks alike. June (28.2) and February (26.9) are the extremes, but Section 7 shows that gap is within what chance produces."),
    figure("31_weekday_pattern", "Share of admissions by weekday against the range expected by chance.", "All seven weekdays sit inside the 95% chance band around 14.29%."),
    H2("4.3  Daily census"), figure("03_daily_census", "Patients in hospital each day, with a 30-day rolling mean and the distribution of daily values.", f"Census averages {K['avg_daily_census']:.0f} and peaks at {K['peak_daily_census']}; on 90% of days it is between 385 and 462. Without a bed capacity field this cannot become an occupancy rate."),
    H2("4.4  Length of stay and billing"),
    figure("32_los_by_admission_type", "Empirical cumulative distribution and violin plot of length of stay by admission type.", "The three admission types have indistinguishable stay distributions (means 15.4 to 15.6 days)."),
    figure("04_distributions", "Distributions of billing amount and length of stay.", "Both are near-uniform: about 1,670 admissions for every stay length from 1 to 30 days; billing runs evenly from below zero to about 52,000."),
    H2("4.5  Who is admitted?"), figure("33_age_pyramid", "Admissions by single year of age and gender.", "An even block from 18 to 85 split 50/50 by gender; real admissions skew older."),
    figure("06_admission_mix_by_age", "Admission-type mix (%) within each age band.", "Emergency, urgent and elective shares barely change with age."),
    H2("4.6  Billing across segments"),
    figure("05_billing_by_condition", "Mean billing with 95% confidence intervals by condition and by insurer (axis zoomed in).", f"Condition means span {n(cond.min())} to {n(cond.max())} ({(cond.max() / cond.min() - 1) * 100:.1f}% apart); insurer means span {(ins.max() / ins.min() - 1) * 100:.1f}%."),
    figure("34_heatmap_condition_insurer", "Mean billing of each condition × insurer cell relative to the overall mean.", "All 30 cells are within ±3% of the average."),
    figure("35_condition_bubble", "Condition profile: mean billing, mean stay, volume (bubble size) and emergency share (colour).", "Six conditions form one cluster; billing differs by about 2% and stay by 0.3 day at most."),
    H2("4.7  Relationships and hospital names"),
    figure("36_condition_medication_test", "Medication and test-result mix within each condition.", "Neither treatment nor test results depend on the condition."),
    figure("37_numeric_hexbin", "Hexbin density plots of age, billing and stay with Spearman correlations.", "All correlations are below 0.01 in size: no relationship between age, stay and billing."),
    figure("38_hospital_long_tail", "Rank-frequency plot of hospital names and the number of admissions per name.", f"{hospital_once:.0f}% of names appear once and the busiest has only {int(d.hospital.value_counts().iloc[0])} admissions, so hospitals cannot be compared.")]

# ---- 5 SQL ------------------------------------------------------------------------------------------------------------
story += section("5  SQL analysis", "The cleaning and analysis are repeated in SQL and reconciled with the Python results, so each headline number is produced two independent ways.")
story += [H2("5.1  Approach"), P("The project ships five <b>MySQL 8</b> scripts (schema and load, cleaning, KPIs, analysis, validation). Because no MySQL server was available while building this report, notebook 04 runs the same logic on <b>DuckDB</b>, an in-process SQL engine with the same window functions and CTEs. "
    "The MySQL scripts were validated in an earlier run (see the validation report). The few dialect differences are listed below.")]
story.append(table([["Topic", "MySQL 8 (sql/*.sql)", "DuckDB (notebook 04)"], ["Text to date", "STR_TO_DATE(x, '%m/%d/%Y')", "strptime(x, '%m/%d/%Y')::DATE"], ["Day difference", "DATEDIFF(b, a)", "date_diff('day', a, b)"], ["Regex replace", "REGEXP_REPLACE(x, p, r, 1, 0, 'i')", "regexp_replace(x, p, r, 'gi')"],
    ["Weekday", "DAYNAME(d), WEEKDAY(d)", "dayname(d), isodow(d)"], ["Percentiles", "not available", "quantile_cont(x, 0.5)"], ["Load CSV", "LOAD DATA LOCAL INFILE", "read_csv or a registered DataFrame"]], [34, 68, 68]))
story += [Spacer(1, 6), H3("The five project SQL files (MySQL 8)"), table([["File", "Purpose"], ["01_schema_load.sql", "create database, staging table and load the CSV"], ["02_cleaning.sql", "deduplicate, tidy text, convert dates, build the clean table and flags"], ["03_kpis.sql", "headline KPIs and census"],
    ["04_analysis.sql", "twenty analysis queries (segments, trends, windows)"], ["05_validation.sql", "rule checks and reconciliation queries"]], [50, 120], bold_first_col=True)]
story += [Spacer(1, 6), H2("5.2  Techniques used"), table([["Block", "Queries", "SQL techniques"], ["A  Build", "staging, cleaning, dimensions, calendar", "ROW_NUMBER, window MIN/MAX, regexp_replace, generate_series"], ["B  KPIs", "Q1 to Q3", "aggregates, cross join, running-total census view"],
    ["C  Trends", "Q4 to Q7", "LAG, running totals, moving-average window frames"], ["D  Segments", "Q8 to Q15", "RANK, NTILE, HAVING, quantile_cont, conditional aggregation, partition percentages"], ["E  Advanced", "Q16 to Q20", "top-N per group, gaps-and-islands, self-join overlap check"],
    ["F  Validation", "rule checks, reconciliation", "UNION ALL checks, Python-vs-SQL comparison"]], [26, 52, 92], bold_first_col=True), Spacer(1, 6),
    H3("Example: daily census as a running total, and high-census episodes as gaps-and-islands")]
story.append(code("""
CREATE VIEW census AS
WITH moves AS (SELECT d, SUM(delta) AS delta FROM
                 (SELECT admission_date AS d, 1 AS delta FROM admissions
                  UNION ALL SELECT discharge_date, -1 FROM admissions) x GROUP BY d)
SELECT c.d, SUM(COALESCE(m.delta, 0)) OVER (ORDER BY c.d) AS patients
FROM dim_date c LEFT JOIN moves m ON m.d = c.d;

WITH hi AS (SELECT d, ROW_NUMBER() OVER (ORDER BY d) AS rn FROM census WHERE patients >= 475),
islands AS (SELECT d, d - CAST(rn AS INTEGER) AS grp FROM hi)
SELECT MIN(d) AS episode_start, MAX(d) AS episode_end, COUNT(*) AS days
FROM islands GROUP BY grp ORDER BY episode_start;
"""))
story += [H2("5.3  Reconciliation with Python")]
rt = [["KPI", "Python", "SQL", "Match"]]
for r in rec.itertuples():
    fmt = (lambda v: f"{v:,.4f}".rstrip("0").rstrip(".")) if r.Python < 1000 else (lambda v: f"{v:,.2f}".rstrip("0").rstrip("."))
    rt.append([r.KPI, fmt(r.Python), fmt(r[3]), "yes" if r[5] else "no"])
story += [table(rt, [64, 42, 42, 22], ["L", "R", "R", "C"]), Spacer(1, 5),
    P("A second check compares the two cleaned tables <b>row by row</b>: across 17 columns and 50,000 rows there are <b>0 differences</b>. Six rule queries (remaining duplicates, discharge before admission, stay outside 1 to 30 days, implausible age, null dates, unflagged negative bills) all return 0 violations."),
    figure("50_sql_monthly_trend", "Monthly admissions with month-on-month change (LAG window function).", "Month-on-month swings of ±10% to ±20% are mostly month-length effects (for example February), not real change."),
    figure("51_sql_moving_average", "Daily admissions with 7-day and 28-day moving averages (window frames).", "The 28-day average stays in a narrow band around 27 a day."),
    figure("52_sql_billing_deciles", "Mean length of stay by billing decile (NTILE) with 95% CI.", "Higher bills do not mean longer stays (Spearman ρ = −0.005)."),
    figure("53_sql_billing_percentiles", "Billing percentiles within each condition (quantile_cont).", "Billing ranges are identical across conditions."),
    figure("54_sql_census_islands", "High-census episodes found with a gaps-and-islands query (threshold 475 patients).", "Six short episodes, 31 days in total; the longest is in autumn 2019 when the census peaked at 500."), ]

# ---- 6 statistics -----------------------------------------------------------------------------------------------------
story += section("6  Statistical testing", "Do segments (insurer, condition, admission type, gender, age) differ in a way that matters?")
story += [P("Eleven pre-specified tests were run: <b>Kruskal-Wallis</b> for numeric measures across groups (no normality assumption), <b>chi-square</b> for associations between categories (all expected counts above 5) and <b>Spearman</b> rank correlation for numeric pairs. "
    "Because eleven tests were run, p-values are <b>Holm-adjusted</b>; because n = 50,000 can make tiny effects significant, an <b>effect size</b> is reported for each. Both group tests assume independent records, which cannot be verified without a patient ID.")]
tr = [["Question", "Test", "Raw p", "Holm p", "Effect", "Size"]]
for r in tests.itertuples(): tr.append([r.question, r.test, f"{r.p_value:.3f}", f"{r.p_holm:.3f}", r.effect_measure, f"{r.effect_size:.4f}"])
story += [table(tr, [58, 28, 17, 17, 28, 22], ["L", "L", "R", "R", "L", "R"]), Spacer(1, 6),
    P(f"{sig_raw} test has a raw p below 0.05 (admission type vs gender, p = {tests.p_value[6]:.3f}); after adjustment it is {tests.p_holm[6]:.2f}. With eleven tests, about one raw p below 0.05 is expected by chance alone (1 − 0.95¹¹ ≈ 43% for at least one)."),
    figure("40_pvalues_raw_vs_holm", "Raw and Holm-adjusted p-values for the eleven tests.", "No test is significant after adjustment."),
    figure("41_effect_sizes", "Each effect size as a percentage of the conventional threshold for a \"small\" effect.", "The largest effect is 12% of a small effect (admission type vs gender, Cramér's V = 0.012)."),
    figure("42_pvalue_histogram", "Histogram of the eleven raw p-values.", f"The p-values are spread evenly, as expected when nothing real is going on (Kolmogorov-Smirnov test vs uniform: p = {ks_p:.2f})."),
    H2("Sensitivity to cleaning choices"), P("Totals depend on how duplicates are handled; averages do not.")]
sr = [["Measure", "Chosen rules", "Without negative bills", "Without age-conflict records"]]
lab = {"admissions": ("Admissions", "{:,.0f}"), "avg_los": ("Average stay (days)", "{:,.2f}"), "avg_billing": ("Average billing", "{:,.2f}"), "net_billing": ("Net billing", "{:,.0f}")}
for k, row in sens.iterrows(): sr.append([lab[k][0]] + [lab[k][1].format(v) for v in row.iloc[:3]])
story += [table(sr, [42, 40, 44, 44], ["L", "R", "R", "R"], bold_first_col=True), Spacer(1, 6),
    figure("43_sensitivity", "Change in each measure under alternative cleaning choices, relative to the chosen rules.", "Dropping all age-conflict records cuts admissions and net billing by about 10% but moves average stay by 0.00% and average billing by +0.05%.")]

# ---- 7 advanced -------------------------------------------------------------------------------------------------------
story += section("7  Advanced analysis", "How sure are we, what can be ruled out, can a model find anything, how does the system behave, and does the data look genuine?")
story += [H2("7.1  How precise are the KPIs? Bootstrap intervals"), P("Each KPI was recomputed on 1,000 resamples of the 50,000 admissions; the middle 95% gives the interval. Admissions are treated as independent, which cannot be verified.")]
br = [["KPI", "Estimate", "95% interval", "Half-width (% of estimate)"]] + [[r.KPI, f"{r.estimate:,.2f}", f"{r.ci_low:,.2f} to {r.ci_high:,.2f}", f"±{r._5:.2f}%"] for r in boot.itertuples()]
story += [table(br, [62, 28, 46, 34], ["L", "R", "R", "R"], bold_first_col=True), Spacer(1, 6),
    figure("60_bootstrap_kpis", "Bootstrap distribution and 95% interval for six KPIs.", "Means are precise to about ±0.5% and shares to about ±0.4 percentage points. Precision is not accuracy: it does not remove the duplicate-assumption risk."),
    H2("7.2  Can segments be shown to be equivalent? TOST"), P("\"Not significantly different\" does not mean \"the same\". Equivalence testing (two one-sided tests) asks whether the true difference lies inside a margin of practical irrelevance, here <b>±3% of the overall mean</b>. All 28 pairs were tested (10 insurer pairs and 15 condition pairs for billing, 3 admission-type pairs for stay) with Holm adjustment.")]
er = [["Family", "Pairs", "Equivalent within ±3%", "Largest difference (% of mean)"]]
for f, g in eq.groupby("family"): er.append([f, str(len(g)), f"{int(g.equivalent.sum())} of {len(g)}", f"{g.diff_pct.abs().max():.2f}%"])
er.append(["<b>All</b>", "<b>28</b>", f"<b>{eq_n} of 28</b>", f"<b>{eq.diff_pct.abs().max():.2f}%</b>"])
story += [table(er, [58, 20, 48, 44], ["L", "R", "R", "R"]), Spacer(1, 6),
    figure("61_equivalence_forest", "Pairwise differences with 90% confidence intervals against the ±3% equivalence band.", "All insurer and admission-type pairs are provably equivalent; 7 of 15 condition pairs are inconclusive at this margin (not different, but not proven equal).", max_h=175 * mm),
    figure("62_equivalence_margin_curve", "Share of the 28 pairs proven equivalent as the margin widens.", "All pairs are equivalent from a margin of about ±3.75%. The margin is a business decision."),
    H2("7.3  How big a difference could this data detect? Power"),
    figure("63_power_mde", "Minimum detectable effect (80% power, α = 0.05) against group size.", "Real differences of about 2% (1.7% to 2.4%) between insurers, conditions or admission types would very probably have shown up, so the null results are informative."),
    H2("7.4  Is any pair of variables related?"),
    figure("64_association_matrix", "Association between 12 variables: Cramér's V (category-category), correlation ratio (category-number), |Spearman| (number-number).", "The largest of 66 pairs is 0.019 (age × month), about a fifth of a \"small\" association (0.10)."),
    H2("7.5  Can a machine-learning model find any signal?"), P("Logistic regression and gradient boosting were cross-validated (5 folds) on three yes/no targets and two numeric targets. Features exclude the target and anything derived from it. A shuffled-label run provides the null baseline.")]
at = auc.pivot(index="target", columns="model", values="auc"); sd_ = auc.pivot(index="target", columns="model", values="sd")
mr = [["Target", "Logistic regression", "Gradient boosting", "Shuffled labels"]] + [[t_, f"{at.loc[t_, 'Logistic regression']:.3f} ± {1.96 * sd_.loc[t_, 'Logistic regression']:.3f}", f"{at.loc[t_, 'Gradient boosting']:.3f} ± {1.96 * sd_.loc[t_, 'Gradient boosting']:.3f}", f"{at.loc[t_, 'Shuffled labels (null)']:.3f} ± {1.96 * sd_.loc[t_, 'Shuffled labels (null)']:.3f}"] for t_ in at.index]
story += [table(mr, [52, 40, 40, 38], ["L", "R", "R", "R"], bold_first_col=True), Paragraph("Cross-validated AUC ± 1.96 SD across folds; 0.50 is a coin flip.", ST["small"]), Spacer(1, 4),
    P(f"For numeric targets the cross-validated R² is {r2.r2[0]:.4f} for billing and {r2.r2[1]:.4f} for length of stay: the other columns explain none of the variance."),
    figure("65_ml_signal_test", "ROC curves, AUC by model and target, and R² for the numeric targets.", "No model beats chance. In real hospital data these tasks would show clear signal (age, condition and admission type matter), another sign the file was generated at random."),
    H2("7.6  Time series"),
    figure("66_acf_census", "Autocorrelation of daily admissions and of daily census.", "Admissions are uncorrelated from day to day (largest |r| = 0.03, inside the ±0.046 band); census memory (r = 0.95 at lag 1, 0.02 at lag 30) is created by length of stay."),
    figure("67_poisson_calendar", "Daily admissions against a Poisson curve, and fitted monthly rate relative to the average.", "Variance ÷ mean = 1.01 (pure Poisson noise); weekday, month and trend together add nothing detectable (likelihood-ratio p = 0.61)."),
    P("June versus February has a nominal p of 0.04, but it is the highest-versus-lowest of 12 months chosen after looking, so it is not convincing evidence of seasonality. The fitted trend is a slight decline of about 0.6% a year, right on the edge of significance (p ≈ 0.05)."),
    figure("68_stl_decomposition", "STL decomposition of monthly admissions per day into trend, seasonal and remainder.", "Seasonal strength is 0.47 and trend strength 0.22; the next chart calibrates what those numbers mean."),
    figure("73_stl_null_reference", "Seasonal and trend strength of 500 pure-noise (Poisson) series versus the observed values.", "8% of noise-only series are as seasonal as the data (no convincing seasonality); only 3% are as trending (a slight decline)."),
    H3("Forecast back-test (last 12 months held out)")]
story.append(table([["Method", "MAE (admissions/day)", "RMSE"]] + [[k, f"{r.MAE:.3f}", f"{r.RMSE:.3f}"] for k, r in fcb.iterrows()], [70, 50, 50], ["L", "R", "R"], bold_first_col=True))
story += [Spacer(1, 4), P("All four methods are within 0.6 to 0.8 admissions per day (2% to 3% of the level). \"Same month last year\" wins, but so do the other recent-level methods against the all-history mean, which points to the slight downward drift rather than a seasonal pattern. With a single 12-point test set the ranking should not be over-read."),
    figure("69_forecast_backtest", "Four simple forecasts compared with the held-out months.", "Practical forecast: about 27 admissions a day."),
    H2("7.7  Little's law and what-if scenarios"), P(f"Little's law says average patients present = arrival rate × average stay. With 27.39 admissions a day and a 15.50-day stay it predicts 424.6 patients against an observed 424.3 (a 0.1% gap), a strong internal-consistency check on the dates. It also supports simple arithmetic scenarios.")]
sc2 = [["Scenario", "Mean stay (days)", "Average census", "Peak census", "Change in average"]] + [[r.scenario, f"{r.mean_stay:.2f}", f"{r.avg_census:.0f}", f"{r.peak_census:.0f}", f"{r._5:+.1f}%" if r._5 else "–"] for r in scen.itertuples()]
story += [table(sc2, [58, 30, 30, 24, 28], ["L", "R", "R", "R", "R"], bold_first_col=True), Spacer(1, 6),
    figure("70_littles_law_scenarios", "Average census under shorter stays and higher admissions, and the census series with stays cut by two days.", "Each day removed from every stay cuts the average census by about 26 patients (about 6%). These are arithmetic scenarios, not forecasts: they hold admissions fixed and ignore clinical constraints."),
    H2("7.8  Does the billing look like real billing?"),
    figure("71_billing_forensics", "Leading-digit distribution against Benford's law, and the cents part of every bill.", "Billing fails Benford's law (χ² p < 0.001) and has no round-number clustering (.00 appears in 0.94% of bills against 1.00% expected). Together with the flat categories, this shows the amounts are simulated."),
    H2("7.9  Are there hidden patient groups?"), P("K-means was run on standardised age, billing, stay, room, month and weekday for a 5,000-row sample, and compared with the same data after each column was shuffled independently."),
    figure("72_cluster_silhouette", "Silhouette score for 2 to 7 clusters, real versus shuffled data.", "Silhouette scores of about 0.11 to 0.13 equal those of the shuffled data and are far from 0.5: no cluster structure beyond a uniform cloud.", width=CW * .8)]

# ---- 8 conclusions ----------------------------------------------------------------------------------------------------
story += section("8  Conclusions and recommendations")
story += [H2("8.1  What the analysis established")] + bullets([
    f"<b>The raw extract cannot be used as delivered.</b> It overstates admissions by {infl_rows:.1f}% and contains an appended block of copies, unparsed dates and messy hospital text.",
    f"<b>The cleaned data is internally consistent.</b> Little's law reproduces the census within 0.1%, the SQL rebuild matches the Python pipeline on every row, and ten quality checks reach {score_clean:.2f}%.",
    "<b>Headline operating picture:</b> about 27 admissions a day, a 15.5-day average stay, a daily census of about 424 (peak 500), average billing of about 25,556, a third of admissions through the emergency route.",
    "<b>Segments do not differ in any way that matters.</b> No test is significant after adjustment, effects are tiny, differences of about 2% would have been detected, and most segment pairs are provably equivalent.",
    "<b>The data behaves like random generation</b> (flat distributions, Poisson daily counts, failed Benford test, no predictive signal, no structure), so it is a good vehicle for demonstrating method and an unsuitable basis for operational decisions."])
story += [H2("8.2  Recommendations")]
story.append(table([["For", "Action", "Why"],
    ["Data owner", "Add stable IDs for patient, admission, hospital and doctor", "Duplicates could be proven, readmissions measured, hospitals compared"], ["Data owner", "Explain negative billing amounts (refund, adjustment or error)", "96 bills are flagged but unexplained"],
    ["Data owner", "Investigate why a block of copies was appended to the file", f"{n(len(raw) - len(d))} surplus rows ({infl_rows:.1f}% inflation)"], ["Data owner", "Export dates as real dates and drop direct identifiers at source", "Removes the need for R3 and R5; reduces privacy risk"],
    ["Data owner", "Add bed capacity by hospital and ward", "Turns the census into an occupancy rate"], ["Analyst", "Report counts with the duplicate assumption stated; prefer averages and ratios", "Totals move about 10% with the assumption, averages by under 0.2%"],
    ["Analyst", "Do not rank insurers, conditions, hospitals or doctors from this file", "No meaningful differences; names are not IDs"], ["Analyst", "Rerun the same pipeline on real data", "Every step is scripted, tested and reconciled"]], [24, 86, 60], bold_first_col=True))
story += [Spacer(1, 8), callout("Bottom line", "The pipeline turns a file that looks complete into one that can be audited. What it reveals is that, even clean, <b>this particular dataset carries no operational signal</b>. "
    "That is a legitimate and useful finding: knowing what a dataset cannot support is part of data quality.", TEAL, colors.HexColor("#E6F4F2"))]

# ---- 9 limitations ----------------------------------------------------------------------------------------------------
story += section("9  Assumptions and limitations")
story.append(table([["Assumption or limit", "Effect on results", "How it was handled"],
    ["Age-only copies are duplicates", "Counts and totals move about 10%; averages barely move", "Evidence in Section 3.2; sensitivity in Section 6"], ["Records are independent", "Intervals and p-values may be too optimistic", "Cannot be tested without a patient ID; stated wherever relevant"],
    ["Column meanings are inferred", "A column may mean something else", "Documented in the data dictionary as inferred"], ["Currency assumed USD", "Absolute billing figures only", "Ratios and comparisons unaffected"],
    ["Census excludes the first 30 days", "Avoids a warm-up bias in the first month", "The longest stay is 30 days"], ["No bed capacity", "Occupancy cannot be calculated", "Census reported as patient counts only"],
    ["Hospital and doctor names are free text", "No hospital- or doctor-level analysis", "Deliberately not attempted"], ["Synthetic data", "Findings do not describe real hospitals", "Stated on every page"],
    ["SQL results run on DuckDB, not MySQL", "MySQL scripts were not rerun for this report", "Same logic; MySQL scripts validated earlier; dialect table in Section 5"], ["Equivalence margin (±3%) is a judgement", "Equivalence claims depend on it", "Margin curve shown in Section 7.2"]], [52, 58, 60], bold_first_col=True))

# ---- appendices -------------------------------------------------------------------------------------------------------
story += section("Appendix A  Data dictionary (cleaned table)")
dd = {"encounter_id": ("integer", "Row number in the cleaned table (1 to 50,000), in file order"), "age": ("integer", "Age in years (18 to 85 after keeping the first row of each group)"), "gender": ("text", "Recorded gender"),
      "blood_type": ("text", "ABO/Rh blood group"), "medical_condition": ("text", "Condition for the admission"), "admission_date": ("date", "Admission date (converted from text)"), "doctor": ("text", "Attending doctor name; not a unique key"),
      "hospital": ("text", "Hospital name after trimming stray commas and \"and\""), "insurance_provider": ("text", "Insurer"), "billing_amount": ("decimal", "Amount billed, 2 decimals, currency assumed USD; may be negative"),
      "room_number": ("integer", "Room number"), "admission_type": ("text", "Emergency, Urgent or Elective"), "discharge_date": ("date", "Discharge date (converted from text)"), "medication": ("text", "Medication recorded"),
      "test_results": ("text", "Normal, Abnormal or Inconclusive"), "age_conflict": ("flag 0/1", "1 if an age-only copy of this admission existed in the raw file"), "billing_exception": ("flag 0/1", "1 if the billing amount is negative"),
      "los_days": ("integer", "Length of stay: discharge date minus admission date (1 to 30)"), "long_stay": ("flag 0/1", "1 if length of stay exceeds 23 days"), "age_band": ("text", "Age group derived from age")}
assert set(dd) == set(d.columns), set(d.columns) ^ set(dd)
story.append(table([["Column", "Type", "Description"]] + [[c, dd[c][0], dd[c][1]] for c in d.columns], [38, 24, 108], bold_first_col=True))
story += section("Appendix B  Reproducing the work")
story += [P("From the project root, install the pinned packages, place the raw CSV in <b>data/raw</b>, and run:")]
story.append(code("""
pip install -r requirements.txt
python python/run_pipeline.py                 # clean data, KPIs, audit, census, statistics
jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
python python/report_figures.py               # workflow diagram and executive dashboard
python python/build_report.py                 # this PDF
pytest tests/ -q                              # unit tests
"""))
story.append(table([["Folder", "Contents"], ["data/raw, data/processed", "raw CSV (never edited); cleaned admissions, daily census, quality audit"], ["notebooks", "00 understanding, 01 cleaning, 02 EDA, 03 statistics, 04 SQL, 05 advanced analysis (all executed)"],
    ["python", "cleaning.py, run_pipeline.py, analysis_utils.py, viz.py, report_figures.py, report_lib.py, build_report.py"], ["sql", "five MySQL 8 scripts: schema/load, cleaning, KPIs, analysis, validation"], ["visuals", f"{len(list(VIS.glob('*.png')))} report-quality charts (200 dpi PNG)"],
    ["reports", "this PDF, markdown reports, KPI/statistics/advanced result tables, SQL reconciliation"], ["documentation", "data dictionary, strategy, learning guide, interview and portfolio notes"], ["presentation, powerbi", "slide deck and Power BI assets"], ["tests", "pytest suite for cleaning rules and statistical helpers"]], [52, 118], bold_first_col=True))
story += section("Appendix C  Glossary")
gl = [("Benford's law", "Expected share of leading digits in many real-world money values (digit 1 about 30%)."), ("Bootstrap", "Resampling the data with replacement to measure how much a statistic would vary."), ("Census", "Number of patients in hospital on a given day."),
      ("Cramér's V", "Strength of association between two categorical variables, from 0 (none) to 1 (perfect)."), ("Effect size", "How large a difference or association is, regardless of sample size."), ("Equivalence test (TOST)", "A test that proves two groups are the same within a stated margin."),
      ("Holm correction", "Adjusts p-values so that running many tests does not create false positives."), ("Kruskal-Wallis", "A rank-based test comparing a numeric measure across groups."), ("Little's law", "Average number present = arrival rate × average time present."),
      ("MDE", "Minimum detectable effect: the smallest true difference a test would catch 80% of the time."), ("Poisson", "Distribution of counts of independent random events; variance equals the mean."), ("AUC", "Area under the ROC curve: 0.5 is a coin flip, 1.0 is perfect prediction."),
      ("Silhouette", "How well separated clusters are, from −1 to 1; around 0.5 or more suggests real structure."), ("STL", "Splits a time series into trend, seasonal and remainder parts.")]
story.append(table([["Term", "Meaning"]] + [[a, b] for a, b in gl], [44, 126], bold_first_col=True))

def bind_headings(items):
    """Merge each H2/H3 with the table that directly follows it so a heading is never stranded at the bottom of a page."""
    out, i = [], 0
    while i < len(items):
        it = items[i]
        if isinstance(it, Paragraph) and it.style.name in ("H2", "H3") and i + 1 < len(items) and isinstance(items[i + 1], (Table, KeepTogether)):
            nxt = items[i + 1]; out.append(KeepTogether([it] + (list(nxt._content) if isinstance(nxt, KeepTogether) else [nxt]))); i += 2
        else: out.append(it); i += 1
    return out
story = bind_headings(story)
story += section("Appendix D  Authorship and AI assistance")
story += [P("<b>Author:</b> Uday Arora."),
    P("<b>AI assistance:</b> this project was developed with the assistance of <b>Claude</b>, an AI assistant made by Anthropic. Claude helped with writing and testing the Python and SQL code, designing the analyses and charts, drafting the notebooks and this report, and checking statements against the output. "
      "The author is responsible for the content and its use."),
    P("<b>Why this is stated:</b> AI assistance is disclosed openly so that readers can judge the work accordingly. The results are reproducible from the code in this repository (Appendix B), and each notebook and test can be re-run to verify them."),
    P("<b>Data:</b> <i>Healthcare Dataset</i> by Prasad Patil, published on Kaggle under the <b>CC0 1.0 public domain</b> dedication (licence checked on the Kaggle page on 16 December 2026). The dataset is synthetic, described by its author as generated with Python's Faker library, and contains no real patients or hospitals. "
      "The file was not downloaded from Kaggle for comparison, so this copy is identified by its SHA-256 checksum (see data/raw/README.md).")]
doc = ReportDoc(str(OUT), cover)
doc.multiBuild(story, canvasmaker=NumberedCanvas)
print("written", OUT, f"{OUT.stat().st_size / 1e6:.1f} MB")
