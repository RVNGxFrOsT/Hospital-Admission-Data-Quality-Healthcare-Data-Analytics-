# Data quality report

## Before and after
| Measure | Raw | Clean |
|---|---|---|
| Rows | 55,500 | 50,000 |
| Missing values | 0 | 0 |
| Exact duplicate rows | 534 | 0 |
| Age-only duplicate groups (after exact removal) | 4,966 | 0 |
| Negative bills | 108 | 96 (flagged) |
| Age range | 13-89 | 18-85 |
| Date columns stored as text | 2 | 0 |

## Decisions
| Issue | Why it matters | Decision | Alternative not chosen |
|---|---|---|---|
| Exact copies (534) | Inflate counts and billing | Remove | Keep: double counts |
| Same record, different age (4,966) | 11% count inflation with the exact copies | Keep first row, flag | Drop both (loses real events); average ages (invents values) |
| Negative bills | May be refunds or errors | Keep, flag | Delete or make positive: changes totals without evidence |
| Hospital punctuation (13,090 changed) | Messy labels | Trim commas and dangling "and" | Reorder words: would be guessing |
| Scrambled name case | Cosmetic | Drop names from analysis | Title-case: unnecessary |
| IQR outliers | Could distort means | None found in age, billing or stay (see notebook 01) | |

## The age assumption
No record has a patient ID, so the duplicates cannot be proven. Supporting evidence: every age under 18 in the raw file sits in a later copy. Sensitivity: removing all 4,966 affected admissions leaves 45,034, with average stay unchanged at 15.50 days and average billing moving from 25,555.69 to 25,569.59. Totals change a lot, averages hardly at all.

## Remaining limitations
Synthetic data; undocumented columns; no patient, location, cost or outcome fields; unknown currency; partial months at both ends.

## Recommended entry rules
1. Unique admission ID issued by the source system.
2. Patient ID, with date of birth instead of typed age.
3. Negative amounts require a reason code.
4. Hospital and doctor chosen from master lists, not free text.

## Added in the 15 December 2026 update
**Where the copies sit.** All 4,966 age-only copies and all 534 exact copies are in the last 10% of the raw file, while their originals are spread evenly; copies differ from originals by −5 to +4 years (never 0). This pattern looks like an appended block, not independent patients. It supports the age assumption but does not prove it.

**Hidden-duplicate scan.** Rules on every column except age and billing, and on doctor + hospital + admission date + room, find 0 further repeats. Case-insensitive name + admission date finds 14 pairs, and only 1 also shares a discharge date; these are treated as chance and kept (residual risk).

**Quality scorecard (ten checks).** Raw 76.37% → clean 99.98%. The only check not at 100% after cleaning is "billing not negative" (99.81%), because the 96 negative bills are flagged and kept by design. Details: notebook 01 and Section 3.3 of the PDF report.
