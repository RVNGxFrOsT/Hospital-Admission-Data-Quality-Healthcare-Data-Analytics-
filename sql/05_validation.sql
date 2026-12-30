USE hospital_dq;
-- Every row should report 0 violations.
SELECT 'duplicate records remain' AS check_name, COUNT(*) AS violations FROM (
  SELECT 1 FROM admissions
  GROUP BY gender, blood_type, medical_condition, admission_date, doctor, hospital,
           insurance_provider, billing_amount, room_number, admission_type, discharge_date,
           medication, test_results
  HAVING COUNT(*) > 1) x
UNION ALL SELECT 'discharge before admission', COUNT(*) FROM admissions WHERE discharge_date < admission_date
UNION ALL SELECT 'LOS outside 1-30', COUNT(*) FROM admissions WHERE los_days NOT BETWEEN 1 AND 30
UNION ALL SELECT 'age outside 0-120', COUNT(*) FROM admissions WHERE age NOT BETWEEN 0 AND 120
UNION ALL SELECT 'null dates', COUNT(*) FROM admissions WHERE admission_date IS NULL OR discharge_date IS NULL
UNION ALL SELECT 'unflagged negative bill', COUNT(*) FROM admissions WHERE billing_amount < 0 AND billing_exception = 0;
