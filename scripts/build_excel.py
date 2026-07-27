import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, PieChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList

flat = pd.read_csv("Healthcare_Visits_Flat.csv")

wb = Workbook()

# ============================================================
# Sheet 1: Raw_Data
# ============================================================
ws_raw = wb.active
ws_raw.title = "Raw_Data"

headers = list(flat.columns)
header_font = Font(bold=True, color="FFFFFF", name="Arial")
header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")

for c, h in enumerate(headers, start=1):
    cell = ws_raw.cell(row=1, column=c, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center")

for r, row in enumerate(flat.itertuples(index=False), start=2):
    for c, val in enumerate(row, start=1):
        ws_raw.cell(row=r, column=c, value=val).font = Font(name="Arial", size=10)

for c, h in enumerate(headers, start=1):
    ws_raw.column_dimensions[get_column_letter(c)].width = max(14, len(h) + 2)

ws_raw.freeze_panes = "A2"
n_rows = flat.shape[0] + 1  # incl header

# Column letters for reference
col = {h: get_column_letter(i + 1) for i, h in enumerate(headers)}

# ============================================================
# Sheet 2: Dashboard (KPI cards computed with formulas)
# ============================================================
ws = wb.create_sheet("Dashboard")
ws.sheet_view.showGridLines = False

title_font = Font(bold=True, size=20, color="1F4E78", name="Arial")
sub_font = Font(italic=True, size=11, color="666666", name="Arial")
kpi_label_font = Font(bold=True, size=11, color="FFFFFF", name="Arial")
kpi_value_font = Font(bold=True, size=22, color="1F4E78", name="Arial")
card_fill = PatternFill(start_color="D9E2F3", end_color="D9E2F3", fill_type="solid")
label_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
thin = Side(style="thin", color="B7C6E0")
box_border = Border(left=thin, right=thin, top=thin, bottom=thin)

ws["B2"] = "Healthcare Analytics Dashboard"
ws["B2"].font = title_font
ws["B3"] = "Prepared by: Akshaya  |  Patient visits, doctor workload, lab results & cost analysis"
ws["B3"].font = sub_font

kpi_defs = [
    ("Average Patient Age",
     f'=ROUND(AVERAGE(Raw_Data!{col["PatientAge"]}2:{col["PatientAge"]}{n_rows}),1)'),
    ("Follow-Up Rate (%)",
     f'=ROUND(100*COUNTIFS(Raw_Data!{col["FollowUpRequired"]}2:{col["FollowUpRequired"]}{n_rows},"Yes",'
     f'Raw_Data!{col["FollowUpCompleted"]}2:{col["FollowUpCompleted"]}{n_rows},"Yes")'
     f'/COUNTIF(Raw_Data!{col["FollowUpRequired"]}2:{col["FollowUpRequired"]}{n_rows},"Yes"),1)'),
    ("Total Visits",
     f'=COUNTA(Raw_Data!{col["VisitID"]}2:{col["VisitID"]}{n_rows})'),
    ("Abnormal Lab Results (%)",
     f'=ROUND(100*COUNTIF(Raw_Data!{col["LabResult"]}2:{col["LabResult"]}{n_rows},"Abnormal")'
     f'/COUNTA(Raw_Data!{col["LabResult"]}2:{col["LabResult"]}{n_rows}),1)'),
    ("Avg Treatment Cost / Visit (₹)",
     f'=ROUND(AVERAGE(Raw_Data!{col["TreatmentCost"]}2:{col["TreatmentCost"]}{n_rows}),0)'),
    ("Total Revenue (₹)",
     f'=ROUND(SUM(Raw_Data!{col["TreatmentCost"]}2:{col["TreatmentCost"]}{n_rows}),0)'),
]

start_row = 5
kpi_col_positions = [2, 5, 8]  # B, E, H
card_width = 2

for i, (label, formula) in enumerate(kpi_defs):
    r = start_row + (i // 3) * 5
    c = kpi_col_positions[i % 3]
    # Label cell (merged)
    ws.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c + card_width)
    lc = ws.cell(row=r, column=c, value=label)
    lc.font = kpi_label_font
    lc.fill = label_fill
    lc.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[r].height = 22
    # Value cell (merged)
    ws.merge_cells(start_row=r + 1, start_column=c, end_row=r + 2, end_column=c + card_width)
    vc = ws.cell(row=r + 1, column=c, value=formula)
    vc.font = kpi_value_font
    vc.fill = card_fill
    vc.alignment = Alignment(horizontal="center", vertical="center")
    for rr in (r, r + 1, r + 2):
        for cc in range(c, c + card_width + 1):
            ws.cell(row=rr, column=cc).border = box_border

for c in range(2, 12):
    ws.column_dimensions[get_column_letter(c)].width = 12

# ============================================================
# Sheet 3: Doctor_Workload (pivot-style summary with formulas)
# ============================================================
ws_doc = wb.create_sheet("Doctor_Workload")
doctors = flat[["DoctorID", "DoctorName", "Department"]].drop_duplicates().sort_values("DoctorID").reset_index(drop=True)

ws_doc.append(["DoctorID", "DoctorName", "Department", "Total Visits", "Avg Treatment Cost", "Abnormal Lab %"])
for cell in ws_doc[1]:
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center")

for i, row in doctors.iterrows():
    r = i + 2
    ws_doc.cell(row=r, column=1, value=row["DoctorID"]).font = Font(name="Arial")
    ws_doc.cell(row=r, column=2, value=row["DoctorName"]).font = Font(name="Arial")
    ws_doc.cell(row=r, column=3, value=row["Department"]).font = Font(name="Arial")
    ws_doc.cell(row=r, column=4,
                value=f'=COUNTIF(Raw_Data!{col["DoctorID"]}2:{col["DoctorID"]}{n_rows},A{r})').font = Font(name="Arial")
    ws_doc.cell(row=r, column=5,
                value=f'=ROUND(AVERAGEIF(Raw_Data!{col["DoctorID"]}2:{col["DoctorID"]}{n_rows},A{r},'
                      f'Raw_Data!{col["TreatmentCost"]}2:{col["TreatmentCost"]}{n_rows}),0)').font = Font(name="Arial")
    ws_doc.cell(row=r, column=6,
                value=f'=ROUND(100*COUNTIFS(Raw_Data!{col["DoctorID"]}2:{col["DoctorID"]}{n_rows},A{r},'
                      f'Raw_Data!{col["LabResult"]}2:{col["LabResult"]}{n_rows},"Abnormal")/D{r},1)').font = Font(name="Arial")

for c in range(1, 7):
    ws_doc.column_dimensions[get_column_letter(c)].width = 18
n_doc_rows = len(doctors) + 1

# ============================================================
# Sheet 4: Condition_Summary
# ============================================================
ws_cond = wb.create_sheet("Condition_Summary")
conditions = sorted(flat["Condition"].unique())
ws_cond.append(["Condition", "Total Visits", "Abnormal %", "Avg Cost", "Total Revenue"])
for cell in ws_cond[1]:
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center")

for i, cond in enumerate(conditions):
    r = i + 2
    ws_cond.cell(row=r, column=1, value=cond).font = Font(name="Arial")
    ws_cond.cell(row=r, column=2,
                 value=f'=COUNTIF(Raw_Data!{col["Condition"]}2:{col["Condition"]}{n_rows},A{r})').font = Font(name="Arial")
    ws_cond.cell(row=r, column=3,
                 value=f'=ROUND(100*COUNTIFS(Raw_Data!{col["Condition"]}2:{col["Condition"]}{n_rows},A{r},'
                       f'Raw_Data!{col["LabResult"]}2:{col["LabResult"]}{n_rows},"Abnormal")/B{r},1)').font = Font(name="Arial")
    ws_cond.cell(row=r, column=4,
                 value=f'=ROUND(AVERAGEIF(Raw_Data!{col["Condition"]}2:{col["Condition"]}{n_rows},A{r},'
                       f'Raw_Data!{col["TreatmentCost"]}2:{col["TreatmentCost"]}{n_rows}),0)').font = Font(name="Arial")
    ws_cond.cell(row=r, column=5,
                 value=f'=ROUND(SUMIF(Raw_Data!{col["Condition"]}2:{col["Condition"]}{n_rows},A{r},'
                       f'Raw_Data!{col["TreatmentCost"]}2:{col["TreatmentCost"]}{n_rows}),0)').font = Font(name="Arial")

for c in range(1, 6):
    ws_cond.column_dimensions[get_column_letter(c)].width = 22
n_cond_rows = len(conditions) + 1

# ============================================================
# Charts on Dashboard sheet
# ============================================================
# Chart 1: Doctor Workload (Bar)
bar1 = BarChart()
bar1.title = "Doctor Workload (Total Visits)"
bar1.y_axis.title = "Visits"
bar1.x_axis.title = "Doctor"
data = Reference(ws_doc, min_col=4, min_row=1, max_row=n_doc_rows)
cats = Reference(ws_doc, min_col=2, min_row=2, max_row=n_doc_rows)
bar1.add_data(data, titles_from_data=True)
bar1.set_categories(cats)
bar1.height, bar1.width = 9, 18
ws.add_chart(bar1, "B18")

# Chart 2: Abnormal Lab % by Condition (Bar)
bar2 = BarChart()
bar2.title = "Abnormal Lab Results % by Condition"
bar2.y_axis.title = "% Abnormal"
data2 = Reference(ws_cond, min_col=3, min_row=1, max_row=n_cond_rows)
cats2 = Reference(ws_cond, min_col=1, min_row=2, max_row=n_cond_rows)
bar2.add_data(data2, titles_from_data=True)
bar2.set_categories(cats2)
bar2.height, bar2.width = 9, 18
ws.add_chart(bar2, "K18")

# Chart 3: Treatment cost by condition (Bar)
bar3 = BarChart()
bar3.title = "Total Revenue by Condition"
bar3.y_axis.title = "Revenue (₹)"
data3 = Reference(ws_cond, min_col=5, min_row=1, max_row=n_cond_rows)
cats3 = Reference(ws_cond, min_col=1, min_row=2, max_row=n_cond_rows)
bar3.add_data(data3, titles_from_data=True)
bar3.set_categories(cats3)
bar3.height, bar3.width = 9, 18
ws.add_chart(bar3, "B37")

# Chart 4: Lab Result split (Pie) - build small helper table first
ws["K5"] = "Lab Result"
ws["L5"] = "Count"
ws["K6"] = "Normal"
ws["K7"] = "Abnormal"
ws["L6"] = f'=COUNTIF(Raw_Data!{col["LabResult"]}2:{col["LabResult"]}{n_rows},"Normal")'
ws["L7"] = f'=COUNTIF(Raw_Data!{col["LabResult"]}2:{col["LabResult"]}{n_rows},"Abnormal")'
for cell in ["K5", "L5"]:
    ws[cell].font = header_font
    ws[cell].fill = header_fill

pie = PieChart()
pie.title = "Lab Results Split"
data4 = Reference(ws, min_col=12, min_row=5, max_row=7)
cats4 = Reference(ws, min_col=11, min_row=6, max_row=7)
pie.add_data(data4, titles_from_data=True)
pie.set_categories(cats4)
pie.dataLabels = DataLabelList()
pie.dataLabels.showPercent = True
pie.height, pie.width = 9, 10
ws.add_chart(pie, "K37")

wb.save("Healthcare_Analytics_Dashboard.xlsx")
print("Saved workbook.")
