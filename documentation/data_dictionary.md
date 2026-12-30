# Data dictionary

File: `data/processed/admissions_clean.csv` · grain: one row per assumed admission · 50,000 rows · key: `encounter_id`.

The source file came without column definitions, so meanings are **inferred** from names and values.

| Column | Type | Meaning | Example | Use | Caveat | Basis | Distinct | Missing |
|---|---|---|---|---|---|---|---|---|
| encounter_id | integer | Surrogate row key | 1 | Primary key | Created here; not a patient ID | Created | 50,000 | 0 |
| age | integer | Patient age at admission, years | 30 | Segmentation | Conflicts in 4,966 records; raw holds 13-89 | Inferred | 68 | 0 |
| gender | text | Recorded gender | Male | Segmentation | None found | Inferred | 2 | 0 |
| blood_type | text | ABO/Rh blood group | B- | Profile only | None found | Inferred | 8 | 0 |
| medical_condition | text | Condition tied to the admission | Cancer | Segmentation | Primary vs secondary not stated | Inferred | 6 | 0 |
| admission_date | date | Date admitted | 2024-01-31 | Trend, census | May 2019 and May 2024 are partial | Inferred | 1,827 | 0 |
| doctor | text | Attending doctor name | Matthew Smith | Not ranked | About 40,000 distinct; no ID | Inferred | 40,341 | 0 |
| hospital | text | Hospital name, punctuation tidied | Sons and Miller | Not ranked | Fragmented names; word order may be wrong | Inferred | 39,635 | 0 |
| insurance_provider | text | Insurer | Blue Cross | Segmentation | None found | Inferred | 5 | 0 |
| billing_amount | decimal | Amount billed (currency assumed USD) | 18856.28 | Billing KPIs | Negatives; meaning unknown | Inferred | 49,760 | 0 |
| room_number | integer | Room number | 328 | Profile only | Not a capacity measure | Inferred | 400 | 0 |
| admission_type | text | Emergency, Urgent or Elective | Urgent | Segmentation | None found | Inferred | 3 | 0 |
| discharge_date | date | Date discharged | 2024-02-02 | Length of stay, census | None found | Inferred | 1,856 | 0 |
| medication | text | Medication recorded | Paracetamol | Mix analysis | One per admission; no dose | Inferred | 5 | 0 |
| test_results | text | Normal, Abnormal, Inconclusive | Normal | Association tests | Which test is not stated | Inferred | 3 | 0 |
| age_conflict | integer | 1 if copies disagreed on age | 0 | Sensitivity analysis | Depends on duplicate assumption | Derived | 2 | 0 |
| billing_exception | integer | 1 if billing is negative | 0 | Exception review | Flag only | Derived | 2 | 0 |
| los_days | integer | Discharge minus admission, days | 2 | ALOS | Same-day stays absent | Derived | 30 | 0 |
| long_stay | integer | 1 if los_days > 23 (75th percentile) | 0 | Long-stay share | Relative, not a clinical threshold | Derived | 2 | 0 |
| age_band | text | 18-29, 30-44, 45-59, 60-74, 75+ | 30-44 | Segmentation | Cut points are our choice | Derived | 5 | 0 |

## Numeric summary

| Column | Min | Median | Mean | Max | Std dev |
|---|---|---|---|---|---|
| age | 18.00 | 52.00 | 51.58 | 85.00 | 19.58 |
| billing_amount | -2,008.49 | 25,541.31 | 25,555.69 | 52,764.28 | 14,215.93 |
| los_days | 1.00 | 15.00 | 15.50 | 30.00 | 8.65 |

Removed: `Name` (no analytical need). Raw columns keep their original names in `data/raw/`.

## Relationships
`Dim_Date`, `Dim_Condition` and `Dim_Insurer` are derived from this table, each one-to-many into it. There is no patient, hospital or doctor key, so no other joins are valid.
