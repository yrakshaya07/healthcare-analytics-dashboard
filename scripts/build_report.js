const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
  WidthType, ShadingType, AlignmentType, BorderStyle
} = require("docx");
const fs = require("fs");

const NAVY = "1F4E78";
const LIGHT = "D9E2F3";

function h1(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_1, spacing: { before: 300, after: 150 } });
}
function h2(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_2, spacing: { before: 240, after: 120 } });
}
function body(text) {
  return new Paragraph({ children: [new TextRun({ text, size: 22 })], spacing: { after: 120 } });
}
function bullet(text) {
  return new Paragraph({
    children: [new TextRun({ text, size: 22 })],
    bullet: { level: 0 },
    spacing: { after: 60 }
  });
}

function kpiCell(label, value) {
  return new TableCell({
    width: { size: 3300, type: WidthType.DXA },
    shading: { type: ShadingType.CLEAR, fill: LIGHT },
    margins: { top: 150, bottom: 150, left: 150, right: 150 },
    children: [
      new Paragraph({ children: [new TextRun({ text: label, bold: true, size: 18, color: "555555" })] }),
      new Paragraph({ children: [new TextRun({ text: value, bold: true, size: 32, color: NAVY })], spacing: { before: 60 } })
    ]
  });
}

const kpiTable = new Table({
  width: { size: 9900, type: WidthType.DXA },
  columnWidths: [3300, 3300, 3300],
  rows: [
    new TableRow({ children: [
      kpiCell("Average Patient Age", "44.6 yrs"),
      kpiCell("Follow-Up Rate", "60.8%"),
      kpiCell("Total Visits Analyzed", "900"),
    ]}),
    new TableRow({ children: [
      kpiCell("Abnormal Lab Results", "26.4%"),
      kpiCell("Avg. Treatment Cost / Visit", "₹2,954"),
      kpiCell("Total Revenue", "₹26,58,195"),
    ]}),
  ]
});

function simpleTable(headerRow, rows) {
  const colWidth = Math.floor(9900 / headerRow.length);
  const mkRow = (cells, isHeader) => new TableRow({
    children: cells.map(c => new TableCell({
      width: { size: colWidth, type: WidthType.DXA },
      shading: isHeader ? { type: ShadingType.CLEAR, fill: NAVY } : undefined,
      margins: { top: 80, bottom: 80, left: 120, right: 120 },
      children: [new Paragraph({
        children: [new TextRun({ text: String(c), bold: isHeader, color: isHeader ? "FFFFFF" : "000000", size: 20 })]
      })]
    }))
  });
  return new Table({
    width: { size: 9900, type: WidthType.DXA },
    rows: [mkRow(headerRow, true), ...rows.map(r => mkRow(r, false))]
  });
}

const doctorRows = [
  ["Dr. A. Verma", "Orthopedics", "87"],
  ["Dr. P. Reddy", "Neurology", "87"],
  ["Dr. L. Pillai", "Dermatology", "85"],
  ["Dr. R. Sharma", "Cardiology", "80"],
  ["Dr. K. Nair", "Pediatrics", "78"],
];

const conditionRows = [
  ["Diabetes", "93", "45.2%"],
  ["Neurological Disorder", "80", "45.0%"],
  ["Cardiac Issue", "105", "41.0%"],
  ["Hypertension", "88", "38.6%"],
];

const doc = new Document({
  sections: [{
    properties: { page: { size: { width: 12240, height: 15840 } } },
    children: [
      new Paragraph({
        children: [new TextRun({ text: "Healthcare Analytics Project", bold: true, size: 44, color: NAVY })],
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun({ text: "Patient Visits · Doctor Workload · Lab Results · Treatment Cost Analysis", italics: true, size: 22, color: "666666" })],
        spacing: { after: 60 }
      }),
      new Paragraph({
        children: [new TextRun({ text: "Prepared by: Akshaya", size: 20, color: "666666" })],
        spacing: { after: 300 }
      }),

      h1("Overview"),
      body("This project analyzes 900 patient visits across 300 patients and 12 doctors spanning 6 departments (Cardiology, Orthopedics, General Medicine, Pediatrics, Neurology, Dermatology). The dataset was modeled in SQL (Patients, Doctors, Visits tables) and visualized in an Excel dashboard, tracking five core KPIs: average patient age, follow-up rate, doctor workload, abnormal lab results, and treatment cost per visit."),

      h1("Key Metrics"),
      kpiTable,

      h1("Key Insights"),
      bullet("Identified patient visit patterns across conditions, with Cardiac Issue, Diabetes, and Fracture cases generating the highest visit volumes."),
      bullet("Highlighted doctor workload pressure points — the top 5 doctors each handled 78-87 visits, well above the department average, signalling capacity strain."),
      bullet("Analyzed abnormal lab result trends: chronic conditions (Diabetes, Cardiac Issue, Neurological Disorder, Hypertension) showed abnormal-result rates of 38-45%, more than double the rate for routine visits."),
      bullet("Evaluated revenue drivers from treatments and visits: Cardiac Issue and Neurological Disorder cases carried the highest average cost per visit (₹6,000-7,400), making them the top revenue contributors despite lower visit counts."),

      h2("Top 5 Doctors by Visit Load"),
      simpleTable(["Doctor", "Department", "Total Visits"], doctorRows),

      new Paragraph({ text: "", spacing: { after: 200 } }),
      h2("Highest Abnormal-Result Conditions"),
      simpleTable(["Condition", "Total Visits", "Abnormal %"], conditionRows),

      h1("Impact"),
      body("This dashboard provides a holistic operational view that helps healthcare organizations improve efficiency, control costs, and enhance patient outcomes — by identifying overloaded doctors, high-risk conditions needing closer lab monitoring, and the biggest drivers of treatment revenue."),

      h1("Tech Stack"),
      body("SQL (schema design + KPI/aggregate queries) · Excel (formula-driven dashboard with live charts) · Python (synthetic dataset generation for testing)."),
    ]
  }]
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("Healthcare_Analytics_Project_Report.docx", buf);
  console.log("done");
});
