# Interview preparation

Use your own words, and only claim what you have run and understood.

## 30 seconds
"I audited a synthetic hospital admissions file of 55,500 rows. Duplicates inflated admissions by 11%. I cleaned it in Python, reproduced the cleaning independently in MySQL, and tested segment differences. None held up, so my recommendation was to fix data capture rather than act on noise."

## 2 minutes
Add: the age-only duplicate assumption and its sensitivity check; flagging negative bills; the census calculation; Kruskal-Wallis and chi-square with Holm adjustment; the Power BI star schema; limitations.

## Technical walk-through
Raw CSV → pandas rules → processed CSV. Separately, MySQL staging table → `ROW_NUMBER` deduplication → KPI queries. Admissions, ages, hospital names, billing and stay match row by row. Power BI reads the processed CSV.

## Questions and answers
**1. Why this dataset?** It is safe to share the analysis and has real-looking quality problems. It is synthetic, which I state first.

**2. What is the business problem?** Raw totals cannot be trusted for reporting.

**3. How did you find the hidden duplicates?** Grouped on every column except age. Groups with more than one row differed by 1 to 5 years.

**4. Why keep the first row?** It is a stated assumption. All under-18 ages sat in later copies, which suggests those were altered. A patient ID would settle it.

**5. Why not delete negative bills?** They could be refunds. I flagged them and showed totals with and without them.

**6. How did you handle missing values?** There were none. I checked; I did not assume.

**7. Python: `drop_duplicates(subset=..., keep='first')`?** It compares only the listed columns and keeps the first occurrence.

**8. Python: why `groupby` with `agg`?** To compute count, min and max per group in one pass.

**9. Python: why did rounding need care?** Halves such as 10693.065 rounded differently in pandas and MySQL. I used an explicit half-up function and the two then matched.

**10. SQL: `ROW_NUMBER` vs `RANK`?** `ROW_NUMBER` is always unique; `RANK` ties and leaves gaps.

**11. SQL: `WHERE` vs `HAVING`?** `WHERE` filters rows before grouping; `HAVING` filters groups.

**12. SQL: how did you compute census?** +1 on admission, −1 on discharge, joined to a calendar, then a running `SUM`.

**13. SQL: why a `LEFT JOIN` from the calendar?** To keep days with no movement.

**14. SQL: why a binary collation?** The default ignores case, which would change what counts as a duplicate.

**15. Why exclude the first 30 days of census?** Patients admitted before the data began are missing, so early counts are too low. 30 days is the longest stay.

**16. Excel: how would you spot duplicates?** `COUNTIFS` on the key columns, or Power Query's Group By. Remove Duplicates alone hides what was removed.

**17. Power BI: why a star schema?** Clear one-to-many filters and reusable dimensions.

**18. DAX: measure vs calculated column?** A column is stored per row; a measure is evaluated in filter context.

**19. DAX: what does `DIVIDE` add?** Safe handling of a zero denominator.

**20. DAX: why `REMOVEFILTERS(Dim_Date)` in census?** Otherwise the date relationship keeps only patients admitted that day.

**21. Statistics: why Kruskal-Wallis?** Billing and stay are close to uniform, not normal. It compares rank distributions.

**22. What is Holm adjustment?** A step-down correction that controls false positives across several tests.

**23. What did p = 0.028 mean?** Little: it failed adjustment and the effect was tiny.

**24. Does a high p-value prove no difference?** No. It means this data gives no evidence of one. Confidence intervals show how large it could be.

**25. Why no machine learning or forecasting?** The variables are essentially unrelated and volumes flat. A model would add complexity without value.

**26. Scenario: finance says their total is higher than yours.** Compare definitions, date filters and duplicate handling, then reconcile row by row.

**27. Scenario: a manager wants a hospital league table.** Explain that most names appear once or twice and have no ID, so a ranking would mislead.

**28. How do you tell a stakeholder there is no insight?** Say what was checked, how sure you are, what action follows, and what data would change the answer.

**29. Biggest challenge?** Deciding what a duplicate is without an ID.

**30. What next with real data?** Patient IDs for readmissions, bed capacity for occupancy, costs for margin.
