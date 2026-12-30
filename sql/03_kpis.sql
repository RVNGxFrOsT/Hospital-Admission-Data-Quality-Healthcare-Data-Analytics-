USE hospital_dq;

-- Q1: How much do duplicates inflate admissions and billing?
SELECT r.rows_raw, c.rows_clean,
       ROUND(100 * (r.rows_raw - c.rows_clean) / c.rows_clean, 2) AS admission_inflation_pct,
       ROUND(100 * (r.bill_raw - c.bill_clean) / c.bill_clean, 2) AS billing_inflation_pct
FROM (SELECT COUNT(*) rows_raw, SUM(billing_amount) bill_raw FROM stg_admissions) r
CROSS JOIN (SELECT COUNT(*) rows_clean, SUM(billing_amount) bill_clean FROM admissions) c;

-- Q2: Baseline KPIs
SELECT COUNT(*) AS admissions,
       ROUND(AVG(los_days), 4) AS avg_los,
       ROUND(SUM(billing_amount), 2) AS net_billing,
       ROUND(AVG(billing_amount), 2) AS avg_billing,
       ROUND(SUM(billing_amount) / SUM(los_days), 2) AS billing_per_day,
       ROUND(100 * AVG(admission_type = 'Emergency'), 3) AS emergency_share_pct,
       ROUND(100 * AVG(test_results = 'Abnormal'), 3) AS abnormal_share_pct,
       ROUND(100 * AVG(billing_exception), 3) AS negative_billing_rate_pct
FROM admissions;

-- Average and peak daily census (running total; first 30 days excluded as warm-up)
WITH moves AS (
  SELECT d, SUM(delta) AS delta FROM (
    SELECT admission_date AS d, 1 AS delta FROM admissions
    UNION ALL
    SELECT discharge_date, -1 FROM admissions) x
  GROUP BY d),
census AS (
  SELECT c.d, SUM(COALESCE(m.delta, 0)) OVER (ORDER BY c.d) AS patients
  FROM dim_date c LEFT JOIN moves m ON m.d = c.d)
SELECT ROUND(AVG(patients), 4) AS avg_daily_census, MAX(patients) AS peak_daily_census
FROM census
WHERE d BETWEEN (SELECT MIN(admission_date) + INTERVAL 30 DAY FROM admissions)
            AND (SELECT MAX(admission_date) FROM admissions);
