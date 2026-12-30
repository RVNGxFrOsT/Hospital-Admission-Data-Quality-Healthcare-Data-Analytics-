# Validation report

*Updated 15 December 2026 after adding notebooks 00, 04 and 05, the expanded notebooks 01 to 03 and the PDF report. The first table is the earlier validation; the second table is this round.*

**Assessment: ready to share with caveats.** Power BI is not tested.

## Tested and passed
| Check | Result |
|---|---|
| Unit and data tests (`pytest`) | 7 passed |
| Three notebooks (original 01 to 03) executed top to bottom | No errors |
| Five SQL scripts on MySQL 8.0.46 | No errors; outputs in `sql_results.txt` |
| Python vs MySQL, row by row (id, age, hospital, billing, stay, conflict flag) | 50,000 of 50,000 match |
| Python vs MySQL KPIs (admissions, stay, billing, census, shares) | Match |
| SQL validation checks | 0 violations |
| Presentation structural validation and visual review | Passed |
| Re-run from the extracted ZIP (pipeline, tests, notebooks, SQL) | Passed |

## Added and tested in this update
| Check | Result |
|---|---|
| `pytest` (original 7 + 13 new: statistical helpers, quality checks, saved-output integrity) | 20 passed |
| Notebooks 00 to 05 executed top to bottom | No errors |
| Notebook 03 statistical tests and sensitivity vs the previous files | Identical |
| SQL logic on **DuckDB 2.0.1** vs Python, row by row (17 columns × 50,000 rows) | 0 differences |
| SQL vs Python, 10 KPIs | All match |
| Six SQL rule checks | 0 violations |
| Little's law (arrival rate × stay) vs observed census | 424.6 vs 424.3 (0.1% gap) |
| PDF report: built, every page rendered and inspected, 46 pages | Layout issues found and fixed (see below) |

**Found and fixed in this round:** age pyramid dropped age 85; several chart legends overlapped data; five statements in the first drafts were wrong or too strong and were corrected against the output (largest effect size, power figures, equivalence counts, a Kolmogorov-Smirnov p-value in the report, and a "no seasonality" claim that a noise simulation showed to be only borderline).

**Not run on MySQL in this round.** The MySQL scripts in `sql/` were validated earlier (table below); the DuckDB notebook repeats their logic but is not a test of MySQL syntax. The new `sql/` content was not changed.

## Found and fixed during the earlier validation
19 billing values differed by 0.01 because pandas and MySQL rounded halves differently. Fixed with a half-up function and covered by a test.

## Not verified
- Power Query, DAX, theme and dashboard layout (no Power BI Desktop here); no `.pbix` or screenshots.
- Whether this copy of the CSV is byte-identical to the file currently on Kaggle (no download access). The licence itself (CC0 1.0) was checked on Kaggle's page on 16 December 2026; the file is identified by SHA-256 in `data/raw/README.md`.
- That age-only copies are true duplicates.
- Column meanings and currency.
- SQL on MySQL Workbench or Windows.
- Whether the age-only copies and the slight (about −0.6% a year) decline in admissions are real features or artefacts of how the data was generated.
- The PDF was checked as rendered images; it was not checked with a screen reader or in other PDF viewers.

## Caveats for any audience
Synthetic data; statistical tests assume independent admissions; partial months at both ends.
