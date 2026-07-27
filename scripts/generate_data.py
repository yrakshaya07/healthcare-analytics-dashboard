import pandas as pd
import numpy as np
import random
from datetime import date, timedelta

random.seed(42)
np.random.seed(42)

# ---------- Doctors ----------
departments = ["Cardiology", "Orthopedics", "General Medicine", "Pediatrics", "Neurology", "Dermatology"]
doctor_names = [
    "Dr. R. Sharma", "Dr. A. Verma", "Dr. S. Iyer", "Dr. K. Nair", "Dr. P. Reddy",
    "Dr. M. Khan", "Dr. N. Gupta", "Dr. J. Rao", "Dr. T. Menon", "Dr. V. Das",
    "Dr. S. Bose", "Dr. L. Pillai"
]
doctors = pd.DataFrame({
    "DoctorID": [f"D{str(i+1).zfill(3)}" for i in range(len(doctor_names))],
    "DoctorName": doctor_names,
    "Department": [departments[i % len(departments)] for i in range(len(doctor_names))]
})

# ---------- Patients ----------
n_patients = 300
genders = ["Male", "Female"]
conditions = ["Diabetes", "Hypertension", "Cardiac Issue", "Fracture", "Respiratory Infection",
              "Skin Allergy", "Neurological Disorder", "General Checkup", "Fever", "Arthritis"]

patients = pd.DataFrame({
    "PatientID": [f"P{str(i+1).zfill(4)}" for i in range(n_patients)],
    "Age": np.random.randint(1, 90, n_patients),
    "Gender": np.random.choice(genders, n_patients),
    "City": np.random.choice(
        ["Hyderabad", "Chennai", "Bengaluru", "Mumbai", "Delhi", "Pune", "Vellore"], n_patients
    )
})

# ---------- Visits ----------
n_visits = 900
start_date = date(2025, 1, 1)
end_date = date(2025, 12, 31)
day_range = (end_date - start_date).days

visit_ids = [f"V{str(i+1).zfill(5)}" for i in range(n_visits)]
visit_patient = np.random.choice(patients["PatientID"], n_visits)
visit_doctor = np.random.choice(doctors["DoctorID"], n_visits)
visit_condition = np.random.choice(conditions, n_visits)
visit_dates = [start_date + timedelta(days=int(np.random.randint(0, day_range))) for _ in range(n_visits)]

def lab_result(cond):
    high_risk = {"Diabetes", "Cardiac Issue", "Neurological Disorder", "Hypertension"}
    p_abnormal = 0.45 if cond in high_risk else 0.18
    return "Abnormal" if random.random() < p_abnormal else "Normal"

lab_results = [lab_result(c) for c in visit_condition]

base_cost = {
    "Diabetes": 2200, "Hypertension": 1800, "Cardiac Issue": 6500, "Fracture": 5200,
    "Respiratory Infection": 1500, "Skin Allergy": 900, "Neurological Disorder": 7200,
    "General Checkup": 600, "Fever": 700, "Arthritis": 2600
}
treatment_cost = [
    max(300, int(np.random.normal(base_cost[c], base_cost[c] * 0.25)))
    for c in visit_condition
]

follow_up_required = [
    "Yes" if (lr == "Abnormal" or c in {"Cardiac Issue", "Neurological Disorder", "Fracture"}) or random.random() < 0.2
    else "No"
    for lr, c in zip(lab_results, visit_condition)
]
follow_up_completed = [
    ("Yes" if random.random() < 0.62 else "No") if fr == "Yes" else "N/A"
    for fr in follow_up_required
]

visits = pd.DataFrame({
    "VisitID": visit_ids,
    "PatientID": visit_patient,
    "DoctorID": visit_doctor,
    "VisitDate": visit_dates,
    "Condition": visit_condition,
    "LabResult": lab_results,
    "TreatmentCost": treatment_cost,
    "FollowUpRequired": follow_up_required,
    "FollowUpCompleted": follow_up_completed,
})

patients.to_csv("Patients.csv", index=False)
doctors.to_csv("Doctors.csv", index=False)
visits.to_csv("Visits.csv", index=False)

flat = visits.merge(patients, on="PatientID").merge(doctors, on="DoctorID")
flat = flat.rename(columns={"Age": "PatientAge", "Gender": "PatientGender"})
flat = flat[[
    "VisitID", "VisitDate", "PatientID", "PatientAge", "PatientGender", "City",
    "DoctorID", "DoctorName", "Department", "Condition", "LabResult",
    "TreatmentCost", "FollowUpRequired", "FollowUpCompleted"
]]
flat.to_csv("Healthcare_Visits_Flat.csv", index=False)

print("Patients:", patients.shape)
print("Doctors:", doctors.shape)
print("Visits:", visits.shape)
print("Flat:", flat.shape)
print(flat.head())
