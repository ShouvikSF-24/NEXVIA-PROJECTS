
from pathlib import Path
from io import StringIO
import subprocess

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "financial"
OUTPUT_DIR = ROOT / "dashboards" / "excel"
OUTPUT_FILE = OUTPUT_DIR / "FinCore_Financial_Analytics.xlsx"

CONTAINER = "supplypulse-postgres"
DB_USER = "supplypulse_user"
DB_NAME = "da04_financial_analytics"

REPORT_VIEWS = {
    "Profit and Loss": "vw_profit_loss",
    "P&L Summary": "vw_profit_loss_summary",
    "Balance Sheet": "vw_balance_sheet",
    "Budget vs Actual": "vw_budget_vs_actual",
    "Department Variance": "vw_department_variance",
    "Trial Balance": "vw_trial_balance",
}

RAW_FILES = {
    "Accounts": "accounts.csv",
    "Departments": "departments.csv",
    "Journal Entries": "journal_entries.csv",
    "Budgets": "budgets.csv",
}


def load_postgres_view(view_name):
    query = f"SELECT * FROM reporting.{view_name};"

    command = [
        "docker", "exec", CONTAINER,
        "psql", "-U", DB_USER, "-d", DB_NAME,
        "-A", "-F", "\t", "-P", "footer=off",
        "-c", query
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"Could not load {view_name}:\n{result.stderr}"
        )

    if not result.stdout.strip():
        raise ValueError(f"{view_name} returned no data.")

    return pd.read_csv(
        StringIO(result.stdout),
        sep="\t"
    )


def load_raw_csv(filename):
    path = RAW / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing source file: {path}")

    return pd.read_csv(path)


def write_dataframe(ws, df, table_name=None):
    ws.append(list(df.columns))

    for row in df.itertuples(index=False, name=None):
        ws.append([
            None if pd.isna(value) else value
            for value in row
        ])

    ws.freeze_panes = "A2"
    ws.sheet_view.showGridLines = False

    if len(df) > 0:
        last_col = get_column_letter(len(df.columns))
        table_ref = f"A1:{last_col}{len(df) + 1}"

        if table_name:
            table = Table(
                displayName=table_name,
                ref=table_ref
            )
            style = TableStyleInfo(
                name="TableStyleMedium2",
                showFirstColumn=False,
                showLastColumn=False,
                showRowStripes=True,
                showColumnStripes=False
            )
            table.tableStyleInfo = style
            ws.add_table(table)

    for cell in ws[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            "solid", fgColor="17365D"
        )
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    ws.row_dimensions[1].height = 25

    for column_cells in ws.columns:
        column_letter = column_cells[0].column_letter
        max_length = max(
            len(str(cell.value or ""))
            for cell in column_cells
        )
        ws.column_dimensions[column_letter].width = min(
            max(max_length + 3, 13), 32
        )

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            header = str(ws.cell(1, cell.column).value).lower()

            if "pct" in header or "margin" in header:
                if isinstance(cell.value, (int, float)):
                    cell.value = cell.value / 100
                cell.number_format = '0.00%;[Red]-0.00%'
            elif any(word in header for word in [
                "amount", "balance", "debit", "credit",
                "revenue", "expense", "budget", "actual",
                "variance", "profit", "loss"
            ]):
                if isinstance(cell.value, (int, float)):
                    cell.number_format = '#,##0.00;[Red](#,##0.00)'

            if "date" in header and cell.value:
                cell.number_format = "dd-mmm-yyyy"


def create_summary(wb, summary_df, department_df):
    ws = wb.create_sheet("Management Summary", 0)
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:F1")
    ws["A1"] = "FINCORE TECHNOLOGIES PVT. LTD."
    ws["A1"].font = Font(
        size=18, bold=True, color="FFFFFF"
    )
    ws["A1"].fill = PatternFill(
        "solid", fgColor="17365D"
    )
    ws["A1"].alignment = Alignment(
        horizontal="center"
    )
    ws.row_dimensions[1].height = 35

    ws.merge_cells("A2:F2")
    ws["A2"] = "FINANCIAL ANALYTICS | FY 2025-26"
    ws["A2"].font = Font(
        size=12, bold=True, color="17365D"
    )
    ws["A2"].alignment = Alignment(
        horizontal="center"
    )

    metrics = summary_df.iloc[0].to_dict()

    labels = [
        ("Total Revenue", "total_revenue"),
        ("Total Expenses", "total_expenses"),
        ("Net Profit / Loss", "net_profit_loss"),
        ("Net Profit Margin", "net_profit_margin_pct"),
    ]

    row = 4
    for label, key in labels:
        ws.cell(row, 1, label)
        value = float(metrics[key])
        if "pct" in key:
            value = value / 100
        ws.cell(row, 2, value)
        ws.cell(row, 1).font = Font(bold=True)
        ws.cell(row, 1).fill = PatternFill(
            "solid", fgColor="D9EAF7"
        )
        ws.cell(row, 2).font = Font(bold=True)
        ws.cell(row, 2).number_format = (
            "0.00%" if "pct" in key
            else '#,##0.00;[Red](#,##0.00)'
        )
        row += 1

    ws["A10"] = "Department Budget Performance"
    ws["A10"].font = Font(
        bold=True, size=13, color="17365D"
    )

    headers = [
        "Department", "Budget", "Actual",
        "Variance", "Variance %", "Status"
    ]

    for col, value in enumerate(headers, 1):
        cell = ws.cell(11, col, value)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            "solid", fgColor="17365D"
        )

    for index, record in enumerate(
        department_df.to_dict("records"), 12
    ):
        values = [
            record["department_name"],
            record["total_budget"],
            record["total_actual"],
            record["total_variance"],
            record["variance_pct"] / 100
            if abs(record["variance_pct"]) > 1
            else record["variance_pct"],
            record["overall_status"],
        ]

        for col, value in enumerate(values, 1):
            ws.cell(index, col, value)

        for col in range(2, 5):
            ws.cell(index, col).number_format = '#,##0.00;[Red](#,##0.00)'

        ws.cell(index, 5).number_format = "0.00%"

    chart = BarChart()
    chart.type = "col"
    chart.style = 10
    chart.title = "Department Budget vs Actual"
    chart.y_axis.title = "Amount (INR)"
    chart.x_axis.title = "Department"
    chart.height = 8
    chart.width = 16

    data = Reference(
        ws, min_col=2, max_col=3,
        min_row=11, max_row=11 + len(department_df)
    )
    categories = Reference(
        ws, min_col=1,
        min_row=12, max_row=11 + len(department_df)
    )

    chart.add_data(data, titles_from_data=True)
    chart.set_categories(categories)
    ws.add_chart(chart, "H4")

    for col, width in {
        "A": 27, "B": 19, "C": 19,
        "D": 19, "E": 16, "F": 20
    }.items():
        ws.column_dimensions[col].width = width

    ws.freeze_panes = "A4"


def main():
    print("=" * 60)
    print("FINCORE - FINANCIAL ANALYTICS WORKBOOK")
    print("=" * 60)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    report_data = {}
    for sheet_name, view_name in REPORT_VIEWS.items():
        print(f"Loading PostgreSQL view: {view_name}")
        report_data[sheet_name] = load_postgres_view(view_name)
        print(f"  Records: {len(report_data[sheet_name])}")

    raw_data = {}
    for sheet_name, filename in RAW_FILES.items():
        print(f"Loading source file: {filename}")
        raw_data[sheet_name] = load_raw_csv(filename)
        print(f"  Records: {len(raw_data[sheet_name])}")

    wb = Workbook()
    wb.remove(wb.active)

    summary_df = report_data["P&L Summary"]
    department_df = report_data["Department Variance"]

    create_summary(wb, summary_df, department_df)

    for sheet_name, df in report_data.items():
        ws = wb.create_sheet(sheet_name)
        table_name = "tbl_" + sheet_name.replace(" ", "")
        write_dataframe(ws, df, table_name)

    for sheet_name, df in raw_data.items():
        ws = wb.create_sheet(sheet_name)
        table_name = "tbl_" + sheet_name.replace(" ", "")
        write_dataframe(ws, df, table_name)

    wb.properties.title = (
        "FinCore Financial Analytics FY 2025-26"
    )
    wb.properties.subject = (
        "Financial reporting and budget analysis"
    )
    wb.properties.creator = (
        "FinCore Technologies Pvt. Ltd."
    )

    wb.save(OUTPUT_FILE)

    print("\n" + "=" * 60)
    print("WORKBOOK CREATED SUCCESSFULLY")
    print("=" * 60)
    print(f"Location: {OUTPUT_FILE}")
    print(f"Reporting sheets: {len(report_data)}")
    print(f"Source data sheets: {len(raw_data)}")
    print("Total worksheets: 11")


if __name__ == "__main__":
    main()
