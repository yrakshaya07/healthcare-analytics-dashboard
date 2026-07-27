"""
run_queries.py
Builds a SQLite database from the CSV files in /data and runs every KPI
query in /sql/healthcare_analytics.sql against it, printing the results.

Usage (from project root):
    python scripts/run_queries.py
"""
import sqlite3
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SQL_FILE = ROOT / "sql" / "healthcare_analytics.sql"
DB_FILE = ROOT / "healthcare.db"

def build_database():
    conn = sqlite3.connect(DB_FILE)

    patients = pd.read_csv(DATA / "Patients.csv")
    doctors = pd.read_csv(DATA / "Doctors.csv")
    visits = pd.read_csv(DATA / "Visits.csv").rename(columns={"Condition": "Condition_"})

    patients.to_sql("Patients", conn, if_exists="replace", index=False)
    doctors.to_sql("Doctors", conn, if_exists="replace", index=False)
    visits.to_sql("Visits", conn, if_exists="replace", index=False)

    return conn

def run_all_queries(conn):
    sql_text = SQL_FILE.read_text()
    raw_statements = [s.strip() for s in sql_text.split(";") if s.strip()]

    # Only run statements that are actually SELECT/WITH queries (the schema
    # section at the top of the .sql file is for reference / re-creating the
    # tables in a real SQL engine; this script loads the CSVs directly instead).
    statements = []
    for s in raw_statements:
        body_no_comments = "\n".join(
            line for line in s.splitlines()
            if not line.strip().startswith("--")
        ).strip()
        if body_no_comments.upper().startswith(("SELECT", "WITH")):
            statements.append(s)

    for i, stmt in enumerate(statements, start=1):
        try:
            df = pd.read_sql_query(stmt, conn)
            print(f"\n===== Query {i} =====")
            print(df.to_string(index=False))
        except Exception as e:
            print(f"\n===== Query {i} FAILED =====")
            print(stmt[:150])
            print(e)

if __name__ == "__main__":
    connection = build_database()
    print(f"SQLite DB built at: {DB_FILE}")
    run_all_queries(connection)
    connection.close()
