-- MySQL 8.0. Run from the project root: mysql --local-infile=1 < sql/01_schema_load.sql
-- Server needs local_infile=ON.
DROP DATABASE IF EXISTS hospital_dq;
CREATE DATABASE hospital_dq CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE hospital_dq;

CREATE TABLE stg_admissions (
  raw_id INT AUTO_INCREMENT PRIMARY KEY,          -- preserves file order
  name VARCHAR(100), age SMALLINT, gender VARCHAR(10), blood_type VARCHAR(5),
  medical_condition VARCHAR(30), date_of_admission VARCHAR(10), doctor VARCHAR(100),
  hospital VARCHAR(150), insurance_provider VARCHAR(30), billing_amount DECIMAL(20,10),
  room_number SMALLINT, admission_type VARCHAR(15), discharge_date VARCHAR(10),
  medication VARCHAR(30), test_results VARCHAR(15)
);

LOAD DATA LOCAL INFILE 'data/raw/healthcare_dataset.csv'
INTO TABLE stg_admissions
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\r\n'
IGNORE 1 LINES
(name, age, gender, blood_type, medical_condition, date_of_admission, doctor, hospital,
 insurance_provider, billing_amount, room_number, admission_type, discharge_date,
 medication, test_results);

SELECT COUNT(*) AS raw_rows FROM stg_admissions;
