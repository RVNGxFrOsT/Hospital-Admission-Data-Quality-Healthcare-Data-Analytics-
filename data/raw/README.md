# Raw data: Healthcare Dataset

| Item | Detail |
|---|---|
| File | `healthcare_dataset.csv` (never edited by this project) |
| Title | Healthcare Dataset |
| Author | Prasad Patil (Kaggle user `prasad22`) |
| Source page | https://www.kaggle.com/datasets/prasad22/healthcare-dataset |
| **Licence** | **CC0 1.0 Universal (Public Domain Dedication)**: https://creativecommons.org/publicdomain/zero/1.0/ |
| Licence checked | 16 December 2026, on the Kaggle dataset page (and the Kaggle metadata mirrored on Baselight) |
| Nature of the data | Entirely synthetic. The author describes it as generated with Python's Faker library; it contains no real patients |
| Rows / columns | 55,500 data rows, 15 columns, Windows (CRLF) line endings |
| SHA-256 | `ca813099390ae1e81207d37bb9c0574774d5a926ff9257ad6f9c2a8189914030` |

## Suggested citation
Prasad Patil. *Healthcare Dataset* [Data set]. Kaggle. https://www.kaggle.com/datasets/prasad22/healthcare-dataset

CC0 does not require attribution, but citing the author is good practice.

## Limits of this check
- The licence was read from Kaggle's published page. I could not download the file from Kaggle to compare it, so this copy is **not proven identical** to Kaggle's current file. Kaggle's page text is also inconsistent about the row count (one version mentions 10,000 records); this copy has 55,500 rows.
- The SHA-256 above lets anyone confirm that the file in this repository is unchanged. `pytest` checks it (`tests/test_outputs.py`).
- If you replace the file with a fresh download, update the checksum and re-run the notebooks, because row counts and results will change if the content differs.
