# 🏥 Healthcare Analytics Dashboard

Patient visits · doctor workload · abnormal lab results · treatment cost analysis.
Prepared by Akshaya.

**🔗 Live app:** [healthcare-analytics-dashboard-akshaya.streamlit.app](https://healthcare-analytics-dashboard-akshaya.streamlit.app/)

---
##  Problem Statement

Hospitals and clinics generate visit-level data every day, but it rarely gets turned into
decisions. Administrators can't easily answer basic operational questions:

- Which doctors are overloaded and at risk of burnout?
- Which conditions are producing the most abnormal lab results — and are patients getting
  the follow-up care they need?
- Where is treatment cost concentrated, and which conditions actually drive revenue?

Without a consolidated view, these patterns stay buried across disconnected records —
leading to uneven doctor workloads, missed follow-ups, and poor cost visibility.

**Goal:** Build an end-to-end analytics solution — from raw visit data to a live,
filterable dashboard — that surfaces these patterns instantly for both technical
(SQL/Excel) and non-technical (web dashboard) stakeholders.

##  Business Impact

- **Workforce planning** — flags doctors carrying above-average visit loads, so admins
  can redistribute patients before burnout affects care quality.
- **Clinical prioritization** — surfaces which conditions have the highest abnormal-lab
  rates, helping direct monitoring resources where they matter most.
- **Financial visibility** — breaks down cost and revenue by condition and department,
  supporting budgeting and resource allocation decisions.

##  Overview

This project answers five core operational questions healthcare administrators care about:

| # | Question | Metric |
|---|---|---|
| 1 | Who are we treating? | Average Patient Age |
| 2 | Are patients getting the care they need after a visit? | Follow-Up Rate |
| 3 | Which doctors are overloaded? | Doctor Workload |
| 4 | Where should clinical attention focus? | Abnormal Lab Result Rate |
| 5 | What's driving cost and revenue? | Treatment Cost / Visit |

Pipeline: **synthetic dataset → SQL analysis → Excel dashboard → interactive Streamlit web app**.

---

##  Features

- **Live filtering** — department, condition, gender, age range, date, all from the sidebar
- **6 real-time KPI cards** — total visits, avg age, follow-up rate, abnormal lab %, avg cost/visit, total revenue
- **5-tab layout:** Overview · Doctor Workload · Lab Results · Cost & Revenue · Raw Data
- **SQL layer** — full schema + 10 KPI/insight queries, runnable standalone via SQLite
- **Excel dashboard** — formula-driven (not hardcoded), with live charts

---

##  Tech Stack
```
| Layer | Tools |
|---|---|
| Data | Python (pandas, numpy) |
| Database | SQLite / SQL |
| BI Dashboard | Excel (openpyxl) |
| Web App | Streamlit, Plotly |
| Reporting | python-docx |
| Deployment | Streamlit Community Cloud |
```
---

##  Folder Structure
```
healthcare-analytics-dashboard/
├── app.py # Streamlit web app (main entry point)
├── data/ # CSV dataset (900 visits, 300 patients, 12 doctors)
│ ├── Patients.csv
│ ├── Doctors.csv
│ ├── Visits.csv
│ └── Healthcare_Visits_Flat.csv # denormalized — good for Power BI / Streamlit
├── sql/
│ └── healthcare_analytics.sql # schema + 5 KPI queries + insight queries
├── scripts/
│ ├── generate_data.py # regenerates the synthetic dataset
│ ├── run_queries.py # loads CSVs into SQLite, runs every SQL query
│ ├── build_excel.py # rebuilds the Excel dashboard from data/
│ └── build_report.js # rebuilds the Word project report
├── outputs/
│ ├── Healthcare_Analytics_Dashboard.xlsx
│ └── Healthcare_Analytics_Project_Report.docx
├── requirements.txt
└── README.md
```

---

##  Setup (VS Code)

1. Open this folder in VS Code.
2. Create a virtual environment (optional but recommended):
```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
```
3. Install dependencies:
```bash
   pip install -r requirements.txt
```

##  Run It

**Streamlit dashboard:**
```bash
streamlit run app.py
```
Opens at `http://localhost:8501`.

**Run all SQL KPI queries against the dataset:**
```bash
python scripts/run_queries.py
```
Builds `healthcare.db` (SQLite) from the CSVs in `data/` and prints the result of every query.

**Regenerate the dataset from scratch:**
```bash
python scripts/generate_data.py
```

**Rebuild the Excel dashboard:**
```bash
python scripts/build_excel.py
```

**Rebuild the Word report** (requires Node + the `docx` npm package):
```bash
node scripts/build_report.js
```

---

##  The 5 KPIs

| KPI | Result |
|---|---|
| Average Patient Age | 44.6 yrs |
| Follow-Up Rate | 60.8% |
| Doctor Workload | up to 87 visits/doctor |
| Abnormal Lab Results | 26.4% overall (up to 45% for chronic conditions) |
| Avg. Treatment Cost / Visit | ₹2,954 |

---

##  Key Insights

- Chronic conditions (Diabetes, Cardiac Issue, Neurological Disorder, Hypertension) show abnormal-lab rates of **38–45%** — flagging where closer lab monitoring pays off.
- The top 5 doctors each carry **78–87 visits**, meaningfully above the department average — a workload-balancing opportunity.
- Cardiac Issue and Neurological Disorder cases have the highest average cost per visit (**₹6,000–7,400**), making them the largest revenue drivers.

---

##  Deploy on Streamlit Community Cloud

1. Push this repo to GitHub (see below).
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub.
3. **New app** → pick this repo → main file `app.py` → **Deploy**.
4. Auto-redeploys on every push to `main`.

## Push to GitHub

```bash
git init
git add .
git commit -m "Healthcare analytics project: SQL + Excel dashboard + Streamlit app"
git branch -M main
git remote add origin https://github.com/yrakshaya07/healthcare-analytics-dashboard.git
git push -u origin main
```

## Notes for Power BI

Import `data/Healthcare_Visits_Flat.csv` directly, or import the three normalized tables
(`Patients.csv`, `Doctors.csv`, `Visits.csv`) and relate them on `PatientID` / `DoctorID` for a
proper star-schema model.

---

##  Author

**Akshaya** — M.Tech Integrated Data Science, VIT Vellore
[GitHub](https://github.com/yrakshaya07)