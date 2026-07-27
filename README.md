# Healthcare Analytics Project

Patient visits · doctor workload · abnormal lab results · treatment cost analysis.
Prepared by Akshaya.

## Folder structure

```
healthcare-analytics-project/
├── data/                        # CSV dataset (900 visits, 300 patients, 12 doctors)
│   ├── Patients.csv
│   ├── Doctors.csv
│   ├── Visits.csv
│   └── Healthcare_Visits_Flat.csv   (denormalized — good for Power BI / Excel)
├── sql/
│   └── healthcare_analytics.sql     # schema + all 5 KPI queries + insight queries
├── scripts/
│   ├── generate_data.py             # regenerates the synthetic dataset
│   ├── run_queries.py               # loads CSVs into SQLite and runs every SQL query
│   ├── build_excel.py               # rebuilds the Excel dashboard from data/
│   └── build_report.js              # rebuilds the Word project report
├── outputs/
│   ├── Healthcare_Analytics_Dashboard.xlsx   # KPI dashboard with live charts
│   └── Healthcare_Analytics_Project_Report.docx
├── requirements.txt
└── README.md
```

## Setup (VS Code)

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

## Run it

**Run all SQL KPI queries against the dataset:**
```bash
python scripts/run_queries.py
```
This builds `healthcare.db` (SQLite) from the CSVs in `data/` and prints the result of every
query in `sql/healthcare_analytics.sql` — including the 5 core KPIs.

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

## The 5 KPIs

| KPI | Result |
|---|---|
| Average Patient Age | 44.6 yrs |
| Follow-Up Rate | 60.8% |
| Doctor Workload | up to 87 visits/doctor |
| Abnormal Lab Results | 26.4% overall (up to 45% for chronic conditions) |
| Avg. Treatment Cost / Visit | ₹2,954 |

## Streamlit app

An interactive dashboard (`app.py`) sits at the project root — filters by department,
condition, and date range; live KPI cards, doctor workload, lab result split, cost/revenue
charts, monthly trend, and a raw-data view with CSV export.

Run locally:
```bash
pip install -r requirements.txt
streamlit run app.py
```
Opens at `http://localhost:8501`.

### Deploy free on Streamlit Community Cloud
1. Push this repo to GitHub (see below).
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub.
3. Click **New app** → pick this repo → set main file to `app.py` → **Deploy**.
4. You get a public URL like `https://yourname-healthcare-analytics.streamlit.app`.

## Push to GitHub

```bash
git init
git add .
git commit -m "Healthcare analytics project: SQL + Excel dashboard + Streamlit app"
git branch -M main
git remote add origin https://github.com/<your-username>/healthcare-analytics-project.git
git push -u origin main
```
(Create the empty repo on GitHub first — no README/license, since this folder already has one.)

## Notes for Power BI

Import `data/Healthcare_Visits_Flat.csv` directly, or import the three normalized tables
(`Patients.csv`, `Doctors.csv`, `Visits.csv`) and relate them on `PatientID` / `DoctorID` if you
want a proper star-schema model.
