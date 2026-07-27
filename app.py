"""
Healthcare Analytics Dashboard — Streamlit app (v2)
Run with: streamlit run app.py
"""
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Healthcare Analytics Dashboard", layout="wide", page_icon="🏥",
                    initial_sidebar_state="expanded")

DATA_PATH = Path(__file__).parent / "data" / "Healthcare_Visits_Flat.csv"

# ---------------------------------------------------------------------
# THEME / CSS
# ---------------------------------------------------------------------
PRIMARY = "#0F4C81"
ACCENT = "#12A594"
WARN = "#E0575B"
BG_CARD = "#F4F7FB"

st.markdown(f"""
<style>
    .stApp {{ background-color: #FAFBFD; }}
    [data-testid="stSidebar"] {{ background-color: #0F1B2D; }}
    [data-testid="stSidebar"] * {{ color: #E8EEF5 !important; }}
    [data-testid="stMetricValue"] {{ color: {PRIMARY}; font-weight: 700; }}
    [data-testid="stMetricLabel"] {{ color: #5B6B7F; font-weight: 600; }}
    div[data-testid="stMetric"] {{
        background-color: white;
        border: 1px solid #E3E9F0;
        border-left: 5px solid {PRIMARY};
        border-radius: 10px;
        padding: 14px 16px 8px 16px;
        box-shadow: 0 1px 3px rgba(15,76,129,0.06);
    }}
    h1 {{ color: {PRIMARY}; font-weight: 800; }}
    h2, h3 {{ color: #1B3A57; font-weight: 700; }}
    .stTabs [data-baseweb="tab-list"] {{ gap: 4px; }}
    .stTabs [data-baseweb="tab"] {{
        background-color: white; border-radius: 8px 8px 0 0; padding: 8px 18px;
        border: 1px solid #E3E9F0; border-bottom: none;
    }}
    .stTabs [aria-selected="true"] {{ background-color: {PRIMARY} !important; color: white !important; }}
</style>
""", unsafe_allow_html=True)

CHART_TEMPLATE = "plotly_white"
COLOR_SEQ = ["#0F4C81", "#12A594", "#E0575B", "#F2A93B", "#7B61FF", "#3AA6B9", "#D46A9F", "#5B6B7F"]

@st.cache_data
def load_data():
    df = pd.read_csv(DATA_PATH, parse_dates=["VisitDate"])
    return df

df = load_data()

# ---------------------------------------------------------------------
# SIDEBAR
# ---------------------------------------------------------------------
st.sidebar.markdown("## 🏥 Filters")
st.sidebar.caption("Slice the dataset — every chart updates live.")

departments = sorted(df["Department"].unique())
selected_dept = st.sidebar.multiselect("Department", departments, default=departments)

conditions = sorted(df["Condition"].unique())
selected_cond = st.sidebar.multiselect("Condition", conditions, default=conditions)

genders = sorted(df["PatientGender"].unique())
selected_gender = st.sidebar.multiselect("Gender", genders, default=genders)

date_min, date_max = df["VisitDate"].min(), df["VisitDate"].max()
date_range = st.sidebar.date_input("Visit date range", (date_min, date_max), min_value=date_min, max_value=date_max)

age_range = st.sidebar.slider("Patient age", int(df["PatientAge"].min()), int(df["PatientAge"].max()),
                               (int(df["PatientAge"].min()), int(df["PatientAge"].max())))

f = df[
    df["Department"].isin(selected_dept)
    & df["Condition"].isin(selected_cond)
    & df["PatientGender"].isin(selected_gender)
    & (df["VisitDate"] >= pd.to_datetime(date_range[0]))
    & (df["VisitDate"] <= pd.to_datetime(date_range[1]))
    & df["PatientAge"].between(*age_range)
]

st.sidebar.divider()
st.sidebar.markdown(f"**{len(f):,}** / {len(df):,} visits match your filters")
st.sidebar.caption("Built by Akshaya · SQL + Excel + Streamlit")

# ---------------------------------------------------------------------
# HEADER
# ---------------------------------------------------------------------
st.title("🏥 Healthcare Analytics Dashboard")
st.caption("Patient visits · doctor workload · lab results · treatment cost — operational intelligence for a healthcare provider")

if len(f) == 0:
    st.warning("No visits match the current filters. Widen your selection in the sidebar.")
    st.stop()

# ---------------------------------------------------------------------
# KPI ROW
# ---------------------------------------------------------------------
avg_age = f["PatientAge"].mean()
followup_required = f[f["FollowUpRequired"] == "Yes"]
followup_rate = (followup_required["FollowUpCompleted"] == "Yes").mean() * 100 if len(followup_required) else 0
abnormal_pct = (f["LabResult"] == "Abnormal").mean() * 100
avg_cost = f["TreatmentCost"].mean()
total_revenue = f["TreatmentCost"].sum()
total_visits = len(f)

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Visits", f"{total_visits:,}")
c2.metric("Avg Patient Age", f"{avg_age:.1f} yrs")
c3.metric("Follow-Up Rate", f"{followup_rate:.1f}%")
c4.metric("Abnormal Labs", f"{abnormal_pct:.1f}%")
c5.metric("Avg Cost / Visit", f"₹{avg_cost:,.0f}")
c6.metric("Total Revenue", f"₹{total_revenue/100000:,.2f}L")

st.write("")

# ---------------------------------------------------------------------
# TABS
# ---------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["📊 Overview", "👨‍⚕️ Doctor Workload", "🧪 Lab Results", "💰 Cost & Revenue", "📋 Raw Data"]
)

# ============================ TAB 1: OVERVIEW ============================
with tab1:
    col1, col2 = st.columns([1.3, 1])

    with col1:
        trend = f.copy()
        trend["Month"] = trend["VisitDate"].dt.to_period("M").astype(str)
        trend_summary = trend.groupby("Month").size().reset_index(name="Visits")
        fig = px.area(trend_summary, x="Month", y="Visits", template=CHART_TEMPLATE,
                       title="Monthly Visit Volume", color_discrete_sequence=[PRIMARY])
        fig.update_traces(line_color=PRIMARY, fillcolor="rgba(15,76,129,0.15)")
        fig.update_layout(margin=dict(t=50, b=10), height=340)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        gender_dept = f.groupby(["PatientGender"]).size().reset_index(name="Visits")
        fig = px.pie(gender_dept, names="PatientGender", values="Visits", hole=0.55,
                     template=CHART_TEMPLATE, title="Visits by Gender",
                     color_discrete_sequence=[PRIMARY, ACCENT])
        fig.update_layout(margin=dict(t=50, b=10), height=340)
        st.plotly_chart(fig, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        cond_vol = f["Condition"].value_counts().reset_index()
        cond_vol.columns = ["Condition", "Visits"]
        fig = px.bar(cond_vol.sort_values("Visits"), x="Visits", y="Condition", orientation="h",
                     template=CHART_TEMPLATE, title="Visit Volume by Condition",
                     color="Visits", color_continuous_scale=["#CFE0F0", PRIMARY])
        fig.update_layout(margin=dict(t=50, b=10), height=380, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col4:
        age_bins = pd.cut(f["PatientAge"], bins=[0, 17, 35, 55, 70, 120],
                           labels=["0-17", "18-35", "36-55", "56-70", "71+"])
        age_summary = f.groupby(age_bins, observed=True).agg(
            Visits=("VisitID", "count"), AvgCost=("TreatmentCost", "mean")
        ).reset_index()
        age_summary.columns = ["AgeBand", "Visits", "AvgCost"]
        fig = px.bar(age_summary, x="AgeBand", y="Visits", template=CHART_TEMPLATE,
                     title="Visits by Age Band", color_discrete_sequence=[ACCENT],
                     hover_data={"AvgCost": ":.0f"})
        fig.update_layout(margin=dict(t=50, b=10), height=380)
        st.plotly_chart(fig, use_container_width=True)

# ============================ TAB 2: DOCTOR WORKLOAD ============================
with tab2:
    workload = f.groupby(["DoctorName", "Department"]).agg(
        Visits=("VisitID", "count"), AvgCost=("TreatmentCost", "mean")
    ).reset_index().sort_values("Visits", ascending=False)

    avg_load = workload["Visits"].mean()
    overloaded = workload[workload["Visits"] > avg_load]

    colA, colB, colC = st.columns(3)
    colA.metric("Doctors Active", f"{workload.shape[0]}")
    colB.metric("Avg Visits / Doctor", f"{avg_load:.0f}")
    colC.metric("Doctors Above Average Load", f"{overloaded.shape[0]}",
                help="Doctors handling more visits than the department average — potential burnout risk")

    fig = px.bar(workload, x="DoctorName", y="Visits", color="Department",
                 template=CHART_TEMPLATE, title="Doctor Workload (Total Visits)",
                 color_discrete_sequence=COLOR_SEQ)
    fig.add_hline(y=avg_load, line_dash="dash", line_color=WARN,
                  annotation_text=f"Avg load: {avg_load:.0f}", annotation_position="top left")
    fig.update_layout(xaxis_title="", height=420, margin=dict(t=50))
    st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        dept_load = f.groupby("Department").size().reset_index(name="Visits")
        fig = px.treemap(dept_load, path=["Department"], values="Visits",
                          template=CHART_TEMPLATE, title="Visit Share by Department",
                          color="Visits", color_continuous_scale=["#CFE0F0", PRIMARY])
        fig.update_layout(margin=dict(t=50, b=10), height=350)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("##### ⚠️ Workload pressure points")
        st.caption("Doctors currently handling above-average visit volume")
        st.dataframe(
            overloaded[["DoctorName", "Department", "Visits", "AvgCost"]]
            .rename(columns={"AvgCost": "Avg Cost (₹)"})
            .style.format({"Avg Cost (₹)": "₹{:.0f}"})
            .background_gradient(subset=["Visits"], cmap="Reds"),
            use_container_width=True, height=350
        )

# ============================ TAB 3: LAB RESULTS ============================
with tab3:
    col1, col2 = st.columns([1, 1.4])
    with col1:
        lab_summary = f["LabResult"].value_counts().reset_index()
        lab_summary.columns = ["LabResult", "Count"]
        fig = px.pie(lab_summary, names="LabResult", values="Count", hole=0.5,
                     template=CHART_TEMPLATE, title="Lab Results Split",
                     color="LabResult", color_discrete_map={"Normal": ACCENT, "Abnormal": WARN})
        fig.update_layout(margin=dict(t=50, b=10), height=380)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        cond_summary = f.groupby("Condition").agg(
            Visits=("VisitID", "count"),
            Abnormal_Pct=("LabResult", lambda x: (x == "Abnormal").mean() * 100)
        ).reset_index().sort_values("Abnormal_Pct", ascending=False)
        fig = px.bar(cond_summary, x="Condition", y="Abnormal_Pct", template=CHART_TEMPLATE,
                     title="Abnormal Lab Result % by Condition", color="Abnormal_Pct",
                     color_continuous_scale=["#F9D3D4", WARN])
        fig.update_layout(xaxis_title="", yaxis_title="% Abnormal", height=380,
                           margin=dict(t=50), coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### 🔍 Highest-risk conditions (abnormal rate vs visit volume)")
    fig = px.scatter(cond_summary, x="Visits", y="Abnormal_Pct", text="Condition",
                      size="Visits", color="Abnormal_Pct", template=CHART_TEMPLATE,
                      color_continuous_scale=["#CFE0F0", WARN], size_max=40)
    fig.update_traces(textposition="top center")
    fig.update_layout(height=420, margin=dict(t=30), xaxis_title="Total Visits", yaxis_title="% Abnormal",
                       coloraxis_showscale=False)
    st.plotly_chart(fig, use_container_width=True)

# ============================ TAB 4: COST & REVENUE ============================
with tab4:
    col1, col2 = st.columns(2)
    with col1:
        rev_summary = f.groupby("Condition")["TreatmentCost"].sum().reset_index().sort_values("TreatmentCost", ascending=False)
        fig = px.bar(rev_summary, x="Condition", y="TreatmentCost", template=CHART_TEMPLATE,
                     title="Total Revenue by Condition", color_discrete_sequence=[PRIMARY])
        fig.update_layout(xaxis_title="", yaxis_title="Revenue (₹)", height=380, margin=dict(t=50))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        dept_cost = f.groupby("Department")["TreatmentCost"].mean().reset_index().sort_values("TreatmentCost", ascending=False)
        fig = px.bar(dept_cost, x="Department", y="TreatmentCost", template=CHART_TEMPLATE,
                     title="Avg Treatment Cost by Department", color_discrete_sequence=[ACCENT])
        fig.update_layout(xaxis_title="", yaxis_title="Avg Cost (₹)", height=380, margin=dict(t=50))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("##### 💵 Cost distribution by condition")
    fig = px.box(f, x="Condition", y="TreatmentCost", template=CHART_TEMPLATE,
                 color="Condition", color_discrete_sequence=COLOR_SEQ)
    fig.update_layout(showlegend=False, height=420, margin=dict(t=30), xaxis_title="", yaxis_title="Cost (₹)")
    st.plotly_chart(fig, use_container_width=True)

# ============================ TAB 5: RAW DATA ============================
with tab5:
    st.markdown("##### Filtered dataset")
    st.dataframe(f, use_container_width=True, height=500)
    st.download_button("⬇️ Download filtered data as CSV", f.to_csv(index=False),
                        "filtered_visits.csv", "text/csv")
