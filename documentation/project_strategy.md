# Project strategy

**Title:** Can This Data Be Trusted? Hospital Admissions Data Quality and Operations Analytics

**Background:** A synthetic extract of admission records (May 2019 to May 2024), treated as if a hospital group wants to use it for reporting. The scenario and stakeholders are our framing.

**Problem:** Duplicates, negative bills and inconsistent text make raw totals unreliable.

**Business objective:** Trustworthy reporting to support capacity and billing review.

**Analytical objective:** Reproducible cleaning, KPIs reconciled across tools, and statistical tests of differences.

| Stakeholder | Decision |
|---|---|
| Data governance lead | Entry validation rules |
| Operations manager | Capacity and long-stay monitoring |
| Finance and billing lead | Billing exception review |

**KPIs:** admissions, average length of stay, net and average billing, billing per inpatient day, average daily census, emergency share, surplus record rate, negative billing rate.

**Questions:** (1) duplicate impact, (2) baselines, (3) quality failures, (4) monthly admissions, (5) stay and billing over time, (6) calendar pattern, (7) billing by insurer, (8) stay by admission type, (9) condition split, (10) admission type by age and gender, (11) medication by condition, (12) stay vs billing, (13) age vs stay and billing, (14) test result associations, (15) negative bill concentration, (16) occupancy peaks, (17) long stays by segment, (18) significance, (19) resemblance to random data.

**Out of scope:** forecasting, machine learning, geography (no location field), profitability, readmissions, provider rankings, clinical effectiveness.

**Architecture:** raw CSV → Python cleaning → processed CSV → notebooks and Power BI. MySQL loads the raw CSV separately and repeats the cleaning as an independent check.
