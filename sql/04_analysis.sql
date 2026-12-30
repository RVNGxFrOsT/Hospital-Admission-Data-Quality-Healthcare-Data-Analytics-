USE hospital_dq;

-- Q4: Monthly trend with month-on-month change and running total (complete months only)
WITH m AS (
  SELECT DATE_FORMAT(admission_date, '%Y-%m') AS ym, COUNT(*) AS admissions,
         ROUND(AVG(los_days), 2) AS avg_los, ROUND(AVG(billing_amount), 0) AS avg_billing
  FROM admissions
  WHERE admission_date >= '2019-06-01' AND admission_date < '2024-05-01'
  GROUP BY ym)
SELECT ym, admissions,
       ROUND(100 * (admissions / LAG(admissions) OVER (ORDER BY ym) - 1), 1) AS mom_pct,
       SUM(admissions) OVER (ORDER BY ym) AS running_total, avg_los, avg_billing
FROM m ORDER BY ym;

-- Q6: Weekday pattern
SELECT DAYNAME(admission_date) AS weekday, COUNT(*) AS admissions,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS share_pct
FROM admissions GROUP BY weekday, WEEKDAY(admission_date) ORDER BY WEEKDAY(admission_date);

-- Q7: Billing by insurer (INNER JOIN, RANK, percentage of total)
SELECT i.insurance_provider, COUNT(*) AS admissions,
       ROUND(AVG(a.billing_amount), 2) AS avg_billing,
       ROUND(100 * SUM(a.billing_amount) / SUM(SUM(a.billing_amount)) OVER (), 2) AS billing_share_pct,
       RANK() OVER (ORDER BY AVG(a.billing_amount) DESC) AS avg_rank
FROM admissions a
INNER JOIN dim_insurer i USING (insurance_provider)
GROUP BY i.insurance_provider ORDER BY avg_rank;

-- Q8: Length of stay by admission type (HAVING guards against small groups)
SELECT admission_type, COUNT(*) AS n, ROUND(AVG(los_days), 3) AS avg_los
FROM admissions GROUP BY admission_type HAVING COUNT(*) >= 100 ORDER BY avg_los DESC;

-- Q9: Admissions and billing by condition (LEFT JOIN keeps every condition)
SELECT c.medical_condition, COUNT(a.encounter_id) AS admissions,
       ROUND(AVG(a.billing_amount), 2) AS avg_billing, ROUND(SUM(a.billing_amount), 0) AS net_billing
FROM dim_condition c
LEFT JOIN admissions a ON a.medical_condition = c.medical_condition
GROUP BY c.medical_condition ORDER BY net_billing DESC;

-- Q10: Admission type by age group and gender (CASE pivot)
SELECT CASE WHEN age < 18 THEN '13-17' WHEN age < 30 THEN '18-29' WHEN age < 45 THEN '30-44'
            WHEN age < 60 THEN '45-59' WHEN age < 75 THEN '60-74' ELSE '75+' END AS age_band,
       gender, COUNT(*) AS n,
       ROUND(100 * AVG(admission_type = 'Emergency'), 1) AS emergency_pct,
       ROUND(100 * AVG(admission_type = 'Urgent'), 1) AS urgent_pct,
       ROUND(100 * AVG(admission_type = 'Elective'), 1) AS elective_pct
FROM admissions GROUP BY age_band, gender ORDER BY age_band, gender;

-- Q11: Medication mix within each condition
SELECT medical_condition, medication, COUNT(*) AS n,
       ROUND(100 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY medical_condition), 1) AS pct_of_condition
FROM admissions GROUP BY medical_condition, medication ORDER BY medical_condition, medication;

-- Q15: Where are the negative bills?
SELECT admission_type, insurance_provider, SUM(billing_exception) AS negative_bills,
       ROUND(100 * AVG(billing_exception), 3) AS rate_pct
FROM admissions GROUP BY admission_type, insurance_provider ORDER BY rate_pct DESC;

-- Q16: Ten busiest days by census
WITH moves AS (
  SELECT d, SUM(delta) AS delta FROM (
    SELECT admission_date AS d, 1 AS delta FROM admissions
    UNION ALL SELECT discharge_date, -1 FROM admissions) x
  GROUP BY d),
census AS (
  SELECT c.d, SUM(COALESCE(m.delta, 0)) OVER (ORDER BY c.d) AS patients
  FROM dim_date c LEFT JOIN moves m ON m.d = c.d)
SELECT d AS census_date, patients FROM census ORDER BY patients DESC, d LIMIT 10;

-- Q17: Long-stay share by condition, compared with the overall share (subquery)
SELECT medical_condition,
       ROUND(100 * AVG(los_days > 23), 2) AS long_stay_pct,
       ROUND(100 * (SELECT AVG(los_days > 23) FROM admissions), 2) AS overall_pct
FROM admissions GROUP BY medical_condition ORDER BY long_stay_pct DESC;

-- Highest three bills per condition (ROW_NUMBER)
WITH r AS (
  SELECT medical_condition, encounter_id, billing_amount,
         ROW_NUMBER() OVER (PARTITION BY medical_condition ORDER BY billing_amount DESC, encounter_id) AS rn
  FROM admissions)
SELECT * FROM r WHERE rn <= 3 ORDER BY medical_condition, rn;
