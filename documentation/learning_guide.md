# Learning guide

## Work through in this order
1. `notebooks/00` to learn what is in the file before changing anything.
2. `notebooks/01` to see how each problem was found and fixed.
3. `sql/02_cleaning.sql` and `notebooks/04` to see the same rules in SQL, reconciled with Python.
4. `notebooks/02` and `03` for exploratory analysis and tests.
5. `notebooks/05` for advanced methods: bootstrap, equivalence tests, power, machine learning, time series, forensics.
6. `reports/Hospital_Admissions_Data_Quality_Report.pdf` to see how the results are communicated.
7. `powerbi/BUILD_GUIDE.md` to build the dashboard yourself.

## Key ideas
- **Grain:** decide what one row means before counting anything.
- **Flag, don't delete:** when you cannot tell error from real event.
- **p-value vs effect size:** one asks whether a difference could be chance, the other whether it is big enough to matter.
- **Multiple testing:** run many tests and some will look significant by luck.

## Practice (answers come from running the code)
1. Change R2 to keep the last copy. Which KPIs move?
2. Write SQL for average stay by insurer and year using `RANK`.
3. Add a DAX measure for urgent share and reconcile it in SQL.
4. Set the long-stay threshold to the 90th percentile. What changes?
5. Explain to a manager why the Obesity billing figure is not "highest" in any useful sense.

## Common mistakes
Deduplicating after aggregating, averaging averages, comparing partial months, calling correlation causation, and ranking 40,000 hospitals with one or two rows each.
- **"No difference" vs "the same":** a non-significant test does not prove two groups are equal. An equivalence test (TOST) does, within a margin you choose; a power analysis says how big a difference you could have detected.
- **Precision is not accuracy:** a tight confidence interval is only as good as the assumptions under it (here, the duplicate rule).
- **Check the data is real:** flat distributions, Benford failures and models that cannot beat a coin flip are signs of generated data.
