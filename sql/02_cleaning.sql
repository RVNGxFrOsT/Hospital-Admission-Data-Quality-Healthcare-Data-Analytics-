USE hospital_dq;

-- Same rules as python/cleaning.py: keep the first row of each record that matches on
-- every column except Age.
CREATE TABLE admissions AS
WITH ranked AS (
  SELECT s.*,
         ROW_NUMBER() OVER (w ORDER BY raw_id) AS rn,
         MIN(age) OVER w AS min_age,
         MAX(age) OVER w AS max_age
  FROM stg_admissions s
  WINDOW w AS (PARTITION BY name, gender, blood_type, medical_condition, date_of_admission,
               doctor, hospital, insurance_provider, billing_amount, room_number,
               admission_type, discharge_date, medication, test_results)
)
SELECT ROW_NUMBER() OVER (ORDER BY raw_id) AS encounter_id,
       age, gender, blood_type, medical_condition,
       STR_TO_DATE(date_of_admission, '%m/%d/%Y') AS admission_date,
       doctor,
       REGEXP_REPLACE(
         REGEXP_REPLACE(REGEXP_REPLACE(hospital, '^[ ,]+|[ ,]+$', ''),
                        '^(and +)+|( +and)+$', '', 1, 0, 'i'),
         '^[ ,]+|[ ,]+$', '') AS hospital,
       insurance_provider,
       ROUND(billing_amount, 2) AS billing_amount,
       room_number, admission_type,
       STR_TO_DATE(discharge_date, '%m/%d/%Y') AS discharge_date,
       medication, test_results,
       DATEDIFF(STR_TO_DATE(discharge_date, '%m/%d/%Y'),
                STR_TO_DATE(date_of_admission, '%m/%d/%Y')) AS los_days,
       IF(min_age <> max_age, 1, 0) AS age_conflict,
       IF(billing_amount < 0, 1, 0) AS billing_exception
FROM ranked
WHERE rn = 1;

ALTER TABLE admissions ADD PRIMARY KEY (encounter_id), ADD INDEX ix_adm (admission_date),
                       ADD INDEX ix_dis (discharge_date);

-- Small dimensions and a calendar (star schema)
CREATE TABLE dim_condition (condition_id INT AUTO_INCREMENT PRIMARY KEY, medical_condition VARCHAR(30) UNIQUE);
INSERT INTO dim_condition (medical_condition) SELECT DISTINCT medical_condition FROM admissions ORDER BY 1;
CREATE TABLE dim_insurer (insurer_id INT AUTO_INCREMENT PRIMARY KEY, insurance_provider VARCHAR(30) UNIQUE);
INSERT INTO dim_insurer (insurance_provider) SELECT DISTINCT insurance_provider FROM admissions ORDER BY 1;

SET SESSION cte_max_recursion_depth = 5000;
CREATE TABLE dim_date (d DATE PRIMARY KEY)
WITH RECURSIVE cal (d) AS (
  SELECT MIN(admission_date) FROM admissions
  UNION ALL
  SELECT d + INTERVAL 1 DAY FROM cal WHERE d < (SELECT MAX(discharge_date) FROM admissions)
)
SELECT d FROM cal;

SELECT COUNT(*) AS clean_rows, SUM(age_conflict) AS age_conflicts,
       SUM(billing_exception) AS negative_bills FROM admissions;
