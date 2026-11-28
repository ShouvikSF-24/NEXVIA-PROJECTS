
from pathlib import Path
import subprocess
import csv

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "outputs" / "financial_dashboard"

CONTAINER = "supplypulse-postgres"
DB_USER = "supplypulse_user"
DB_NAME = "da04_financial_analytics"

REPORT_VIEWS = {
    "profit_loss.csv": "vw_profit_loss",
    "profit_loss_summary.csv": "vw_profit_loss_summary",
    "balance_sheet.csv": "vw_balance_sheet",
    "budget_vs_actual.csv": "vw_budget_vs_actual",
    "department_variance.csv": "vw_department_variance",
    "trial_balance.csv": "vw_trial_balance",
}


def export_view(filename, view_name):
    output_path = OUTPUT_DIR / filename

    if output_path.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing file: {output_path}"
        )

    query = f"""
        COPY (
            SELECT * FROM reporting.{view_name}
        ) TO STDOUT WITH (FORMAT CSV, HEADER TRUE);
    """

    command = [
        "docker", "exec", "-i", CONTAINER,
        "psql", "-X", "-q",
        "-U", DB_USER,
        "-d", DB_NAME,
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
            f"Export failed for {view_name}:\n{result.stderr}"
        )

    lines = result.stdout.splitlines()

    if len(lines) < 2:
        raise ValueError(
            f"{view_name} returned no data."
        )

    with output_path.open(
        "w", newline="", encoding="utf-8-sig"
    ) as file:
        file.write(result.stdout)

    with output_path.open(
        "r", newline="", encoding="utf-8-sig"
    ) as file:
        row_count = sum(1 for _ in csv.reader(file)) - 1

    print(
        f"EXPORTED: {filename} | "
        f"Records: {row_count} | "
        f"Size: {output_path.stat().st_size:,} bytes"
    )


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("DA-04 FINANCIAL DASHBOARD DATA EXPORT")
    print("=" * 60)

    for filename, view_name in REPORT_VIEWS.items():
        export_view(filename, view_name)

    print("=" * 60)
    print("ALL SIX REPORTING VIEWS EXPORTED SUCCESSFULLY")
    print("=" * 60)


if __name__ == "__main__":
    main()
