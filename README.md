# Can This Data Be Trusted? Hospital Admissions Data Quality and Operations Analytics

> **Synthetic data.** No real patients or hospitals. Findings are a demonstration of method.

## Problem
Duplicates, negative bills and messy text make raw admission totals unreliable.

## Key verified results
- 55,500 rows reduce to 50,000 admissions (11.0% inflation), assuming age-only copies are duplicates. All copies sit in the last 10% of the raw file (evidence in notebook 01).
- Data quality score (ten checks) rises from 76.37% to 99.98%.
- Average stay 15.50 days; average billing 25,555.69 (currency assumed USD).
- Average daily census 424.3, peak 500; Little's law reproduces it within 0.1%.
- None of 11 statistical tests is significant after Holm adjustment; every effect is under 13% of a "small" effect.
- 21 of 28 segment pairs are provably equivalent within ±3% (TOST); differences of about 2% would have been detected.
- Machine-learning models score AUC ≈ 0.50 and R² ≈ 0; billing fails Benford's law and has no round amounts: the data behaves like random generation.
- SQL (run on DuckDB) reproduces all 50,000 cleaned rows and all KPIs with zero differences. The MySQL 8 scripts in `sql/` were validated in an earlier run.

![Executive dashboard](visuals/81_executive_dashboard.png)

## Report
**[`reports/Hospital_Admissions_Data_Quality_Report.pdf`](reports/Hospital_Admissions_Data_Quality_Report.pdf)**: 46-page professional report (executive summary, data understanding, cleaning, EDA, SQL, statistics, advanced analysis, recommendations, appendices) with 50 charts of many types. Rebuild with `python python/build_report.py`.

## Notebooks
| Notebook | Content |
|---|---|
| `00_data_understanding` | file anatomy, column inventory, cardinality, categorical and numeric profiles, time coverage, key analysis, what the data can answer |
| `01_data_quality_cleaning` | duplicate forensics, hidden-duplicate scan, six cleaning rules, outliers, before/after waterfall, quality scorecard, decision log |
| `02_eda` | calendar heatmap, census, ECDF and violin, age pyramid, confidence-interval dot plots, bubble, hexbin, long-tail charts |
| `03_statistics` | 11 tests, Holm correction, effect sizes, p-value diagnostics, sensitivity to cleaning |
| `04_sql_analysis` | 20 queries on DuckDB: window functions, calendar table, gaps-and-islands, self-join checks, Python-vs-SQL reconciliation |
| `05_advanced_analysis` | bootstrap, equivalence tests, power, association map, machine learning, time series (ACF, Poisson, STL, back-test), Little's law scenarios, Benford forensics, clustering |

## Stack
Python (pandas, SciPy, statsmodels, scikit-learn, Matplotlib, ReportLab), DuckDB and MySQL 8, Power BI (build assets only).

## Method
Raw CSV → Python cleaning → notebooks → processed CSV and result tables → PDF report and Power BI. SQL independently repeats the cleaning and is reconciled row by row.

## Run
```bash
pip install -r requirements.txt
python python/run_pipeline.py
jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb   # 00 to 05, about 2 minutes
python python/report_figures.py && python python/build_report.py       # workflow + dashboard charts, PDF report
pytest -q tests
mysql --local-infile=1 -u root -p < sql/01_schema_load.sql              # run from the project root
mysql -u root -p < sql/02_cleaning.sql
```
Then run `sql/03` to `05`. Notebook 04 needs no database server: it runs the same SQL logic on DuckDB. Enable `local_infile` on the server first (`SET GLOBAL local_infile=1;`). In MySQL Workbench, run the scripts in order and use a full path in `LOAD DATA`.

The load script expects Windows line endings (`\r\n`), as in the original file. Git can change these; the `.gitattributes` file prevents it.

## Structure
`data/` · `python/` · `notebooks/` · `sql/` · `powerbi/` · `reports/` · `visuals/` · `documentation/` · `presentation/` · `tests/`

## Data source and licence
The raw file is `data/raw/healthcare_dataset.csv`, the **Healthcare Dataset by Prasad Patil on Kaggle** ([source](https://www.kaggle.com/datasets/prasad22/healthcare-dataset)), published under **CC0 1.0 (public domain)**. Licence checked on 16 December 2026; the data card with citation and a SHA-256 checksum is in [`data/raw/README.md`](data/raw/README.md). The data is entirely synthetic (the author describes it as generated with Python's Faker library). I could not download the file from Kaggle to compare it, so this copy is not proven identical to Kaggle's current file; a test (`pytest`) checks it has not been changed since it was recorded here.

## Limitations
No patient ID, location, cost, outcome or bed capacity. Column meanings are inferred. Partial months at both ends. The Power BI assets are untested. The notebook 04 SQL ran on DuckDB, not MySQL.

## Author and AI assistance
Created by **Uday Arora**. This project was developed with the assistance of **Claude** (an AI assistant by Anthropic), which helped with code, analysis design, charts, notebooks and the report. The author is responsible for the content. All results are reproducible from the code in this repository.
