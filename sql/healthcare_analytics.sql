/* =====================================================================
   HEALTHCARE ANALYTICS PROJECT
   Schema + KPI queries
   Tables: Patients, Doctors, Visits
   ===================================================================== */

-- ---------------------------------------------------------------------
-- 1. SCHEMA
-- ---------------------------------------------------------------------
CREATE TABLE Patients (
    PatientID   VARCHAR(6)  PRIMARY KEY,
    Age         INT NOT NULL,
    Gender      VARCHAR(10),
    City        VARCHAR(50)
);

CREATE TABLE Doctors (
    DoctorID    VARCHAR(6)  PRIMARY KEY,
    DoctorName  VARCHAR(100),
    Department  VARCHAR(50)
);

CREATE TABLE Visits (
    VisitID            VARCHAR(6)  PRIMARY KEY,
    PatientID          VARCHAR(6)  REFERENCES Patients(PatientID),
    DoctorID           VARCHAR(6)  REFERENCES Doctors(DoctorID),
    VisitDate          DATE,
    Condition_          VARCHAR(50),
    LabResult           VARCHAR(10),   -- 'Normal' / 'Abnormal'
    TreatmentCost        DECIMAL(10,2),
    FollowUpRequired     VARCHAR(3),   -- 'Yes' / 'No'
    FollowUpCompleted    VARCHAR(3)    -- 'Yes' / 'No' / 'N/A'
);

-- ---------------------------------------------------------------------
-- 2. KPI QUERIES (the 5 metrics from the dashboard)
-- ---------------------------------------------------------------------

-- 2.1 Average Patient Age
SELECT ROUND(AVG(Age), 1) AS Average_Patient_Age
FROM Patients;

-- 2.2 Follow-Up Rate (% of required follow-ups that were completed)
SELECT
    ROUND(
        100.0 * SUM(CASE WHEN FollowUpRequired = 'Yes' AND FollowUpCompleted = 'Yes' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN FollowUpRequired = 'Yes' THEN 1 ELSE 0 END), 0)
    , 1) AS FollowUp_Rate_Pct
FROM Visits;

-- 2.3 Doctor Workload (visits handled per doctor, busiest first)
SELECT
    d.DoctorName,
    d.Department,
    COUNT(v.VisitID) AS Total_Visits
FROM Visits v
JOIN Doctors d ON v.DoctorID = d.DoctorID
GROUP BY d.DoctorID, d.DoctorName, d.Department
ORDER BY Total_Visits DESC;

-- 2.4 Abnormal Lab Results (% of visits flagged abnormal, by condition)
SELECT
    Condition_,
    COUNT(*) AS Total_Visits,
    SUM(CASE WHEN LabResult = 'Abnormal' THEN 1 ELSE 0 END) AS Abnormal_Count,
    ROUND(100.0 * SUM(CASE WHEN LabResult = 'Abnormal' THEN 1 ELSE 0 END) / COUNT(*), 1) AS Abnormal_Pct
FROM Visits
GROUP BY Condition_
ORDER BY Abnormal_Pct DESC;

-- 2.5 Treatment Cost per Visit (overall + by department)
SELECT ROUND(AVG(TreatmentCost), 2) AS Avg_Treatment_Cost_Per_Visit
FROM Visits;

SELECT
    d.Department,
    ROUND(AVG(v.TreatmentCost), 2) AS Avg_Cost_Per_Visit,
    ROUND(SUM(v.TreatmentCost), 2) AS Total_Revenue
FROM Visits v
JOIN Doctors d ON v.DoctorID = d.DoctorID
GROUP BY d.Department
ORDER BY Total_Revenue DESC;

-- ---------------------------------------------------------------------
-- 3. SUPPORTING / KEY INSIGHT QUERIES
-- ---------------------------------------------------------------------

-- 3.1 Patient visit patterns across conditions (monthly trend)
SELECT
    strftime('%Y-%m', VisitDate) AS Visit_Month,
    Condition_,
    COUNT(*) AS Visit_Count
FROM Visits
GROUP BY Visit_Month, Condition_
ORDER BY Visit_Month, Visit_Count DESC;

-- 3.2 Doctor workload pressure points (doctors above average visit load)
WITH doctor_load AS (
    SELECT DoctorID, COUNT(*) AS Visits
    FROM Visits
    GROUP BY DoctorID
)
SELECT
    d.DoctorName,
    d.Department,
    dl.Visits
FROM doctor_load dl
JOIN Doctors d ON d.DoctorID = dl.DoctorID
WHERE dl.Visits > (SELECT AVG(Visits) FROM doctor_load)
ORDER BY dl.Visits DESC;

-- 3.3 Revenue drivers: top conditions by total treatment revenue
SELECT
    Condition_,
    COUNT(*) AS Visits,
    ROUND(SUM(TreatmentCost), 2) AS Total_Revenue,
    ROUND(AVG(TreatmentCost), 2) AS Avg_Cost
FROM Visits
GROUP BY Condition_
ORDER BY Total_Revenue DESC;

-- 3.4 Age-band breakdown (for demographic insight)
SELECT
    CASE
        WHEN p.Age < 18 THEN '0-17'
        WHEN p.Age BETWEEN 18 AND 35 THEN '18-35'
        WHEN p.Age BETWEEN 36 AND 55 THEN '36-55'
        WHEN p.Age BETWEEN 56 AND 70 THEN '56-70'
        ELSE '71+'
    END AS Age_Band,
    COUNT(v.VisitID) AS Visits,
    ROUND(AVG(v.TreatmentCost), 2) AS Avg_Cost
FROM Visits v
JOIN Patients p ON v.PatientID = p.PatientID
GROUP BY Age_Band
ORDER BY Age_Band;
