
from pathlib import Path
import pandas as pd
import numpy as np

# ============================================================
# DA-04: FINANCIAL DATA GENERATOR
# Company: FinCore Technologies Pvt. Ltd.
# Financial Year: April 2025 - March 2026
# Currency: INR
# ============================================================

ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = ROOT / "data" / "raw" / "financial"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

RNG = np.random.default_rng(42)

START_DATE = pd.Timestamp("2025-04-01")
END_DATE = pd.Timestamp("2026-03-31")

# ------------------------------------------------------------
# 1. CHART OF ACCOUNTS
# ------------------------------------------------------------

accounts = [
    (1000, "Cash and Bank", "Asset", "Debit"),
    (1100, "Accounts Receivable", "Asset", "Debit"),
    (1200, "Office Equipment", "Asset", "Debit"),
    (1250, "Accumulated Depreciation", "Contra Asset", "Credit"),
    (2000, "Accounts Payable", "Liability", "Credit"),
    (2100, "Bank Loan", "Liability", "Credit"),
    (3000, "Share Capital", "Equity", "Credit"),
    (3100, "Retained Earnings", "Equity", "Credit"),
    (4000, "Service Revenue", "Revenue", "Credit"),
    (4100, "Consulting Revenue", "Revenue", "Credit"),
    (5000, "Employee Salaries", "Expense", "Debit"),
    (5100, "Marketing Expense", "Expense", "Debit"),
    (5200, "Technology Expense", "Expense", "Debit"),
    (5300, "Office and Administration", "Expense", "Debit"),
    (5400, "Operations Expense", "Expense", "Debit"),
    (5500, "Depreciation Expense", "Expense", "Debit"),
    (5600, "Interest Expense", "Expense", "Debit"),
]

account_df = pd.DataFrame(
    accounts,
    columns=[
        "account_code",
        "account_name",
        "account_type",
        "normal_balance"
    ]
)

# ------------------------------------------------------------
# 2. DEPARTMENTS
# ------------------------------------------------------------

departments = [
    (1, "Technology"),
    (2, "Sales and Marketing"),
    (3, "Operations"),
    (4, "Human Resources"),
    (5, "Finance"),
]

department_df = pd.DataFrame(
    departments,
    columns=["department_id", "department_name"]
)

# ------------------------------------------------------------
# 3. JOURNAL ENTRY GENERATION
# ------------------------------------------------------------

journal_rows = []
journal_counter = 1


def add_transaction(date, debit_account, credit_account,
                    amount, department_id, description):

    global journal_counter

    amount = round(float(amount), 2)

    if amount <= 0:
        raise ValueError("Transaction amount must be positive.")

    if debit_account == credit_account:
        raise ValueError("Debit and credit accounts must differ.")

    journal_id = f"JE{journal_counter:06d}"
    journal_counter += 1

    common = {
        "journal_id": journal_id,
        "entry_date": pd.Timestamp(date),
        "department_id": department_id,
        "description": description
    }

    # Debit line
    journal_rows.append({
        **common,
        "account_code": debit_account,
        "debit": amount,
        "credit": 0.0
    })

    # Credit line
    journal_rows.append({
        **common,
        "account_code": credit_account,
        "debit": 0.0,
        "credit": amount
    })


# ------------------------------------------------------------
# 4. OPENING CAPITAL AND FINANCING
# ------------------------------------------------------------

add_transaction(
    START_DATE, 1000, 3000,
    5_000_000, 5, "Initial share capital"
)

add_transaction(
    START_DATE, 1000, 2100,
    1_500_000, 5, "Business bank loan"
)

add_transaction(
    START_DATE + pd.Timedelta(days=5),
    1200, 1000,
    600_000, 1, "Office equipment purchase"
)

# ------------------------------------------------------------
# 5. MONTHLY FINANCIAL TRANSACTIONS
# ------------------------------------------------------------

salary_by_department = {
    1: 420000,
    2: 250000,
    3: 280000,
    4: 140000,
    5: 160000
}

monthly_budget_by_department = {
    1: 520000,
    2: 370000,
    3: 390000,
    4: 190000,
    5: 210000
}

for month_number in range(12):

    month_start = START_DATE + pd.DateOffset(
        months=month_number
    )

    month_end = month_start + pd.offsets.MonthEnd(0)

    # Revenue increases gradually through the year
    growth_factor = 1 + (month_number * 0.025)

    service_revenue = (
        1_100_000 * growth_factor
        * RNG.uniform(0.90, 1.12)
    )

    consulting_revenue = (
        350_000 * growth_factor
        * RNG.uniform(0.85, 1.15)
    )

    add_transaction(
        month_end, 1000, 4000,
        service_revenue, 2, "Monthly service revenue"
    )

    add_transaction(
        month_end, 1000, 4100,
        consulting_revenue, 2, "Monthly consulting revenue"
    )

    # Department expenses
    for department_id, base_salary in salary_by_department.items():

        salary = base_salary * RNG.uniform(0.96, 1.08)

        add_transaction(
            month_end, 5000, 1000,
            salary, department_id, "Monthly employee salaries"
        )

    # Marketing expenses
    marketing = RNG.uniform(80000, 150000)

    add_transaction(
        month_end, 5100, 1000,
        marketing, 2, "Monthly marketing campaign"
    )

    # Technology expenses
    technology = RNG.uniform(100000, 180000)

    add_transaction(
        month_end, 5200, 1000,
        technology, 1, "Cloud and technology expenses"
    )

    # Operations expenses
    operations = RNG.uniform(90000, 160000)

    add_transaction(
        month_end, 5400, 1000,
        operations, 3, "Monthly operations expenses"
    )

    # Office and administrative expenses
    admin = RNG.uniform(60000, 110000)

    add_transaction(
        month_end, 5300, 1000,
        admin, 5, "Administrative expenses"
    )

    # Depreciation
    add_transaction(
        month_end, 5500, 1250,
        15000, 1, "Monthly equipment depreciation"
    )

    # Interest expense
    add_transaction(
        month_end, 5600, 1000,
        12000, 5, "Monthly loan interest"
    )

# ------------------------------------------------------------
# 6. BUDGET GENERATION
# ------------------------------------------------------------

budget_rows = []

for month_number in range(12):

    month_start = START_DATE + pd.DateOffset(
        months=month_number
    )

    for department_id, base_budget in (
        monthly_budget_by_department.items()
    ):

        budget = base_budget * RNG.uniform(0.95, 1.08)

        budget_rows.append({
            "budget_id": (
                f"BUD{month_number + 1:02d}"
                f"{department_id:02d}"
            ),
            "budget_month": month_start.strftime("%Y-%m"),
            "department_id": department_id,
            "budget_amount": round(float(budget), 2),
            "currency": "INR"
        })

# ------------------------------------------------------------
# 7. CREATE DATAFRAMES
# ------------------------------------------------------------

journal_df = pd.DataFrame(journal_rows)

journal_df["entry_date"] = (
    journal_df["entry_date"].dt.strftime("%Y-%m-%d")
)

budget_df = pd.DataFrame(budget_rows)

# ------------------------------------------------------------
# 8. VALIDATION
# ------------------------------------------------------------

print("\n========== FINCORE FINANCIAL DATA VALIDATION ==========")

journal_totals = journal_df.groupby("journal_id").agg(
    total_debit=("debit", "sum"),
    total_credit=("credit", "sum")
)

unbalanced_entries = journal_totals[
    ~np.isclose(
        journal_totals["total_debit"],
        journal_totals["total_credit"],
        atol=0.01
    )
]

print("Journal entries:", journal_df["journal_id"].nunique())
print("Journal lines:", len(journal_df))
print("Accounts:", len(account_df))
print("Departments:", len(department_df))
print("Budget records:", len(budget_df))

print("\nTotal debits:", round(journal_df["debit"].sum(), 2))
print("Total credits:", round(journal_df["credit"].sum(), 2))
print("Unbalanced journal entries:", len(unbalanced_entries))

assert len(unbalanced_entries) == 0
assert np.isclose(
    journal_df["debit"].sum(),
    journal_df["credit"].sum(),
    atol=0.01
)

assert journal_df["account_code"].isin(
    account_df["account_code"]
).all()

assert journal_df["department_id"].isin(
    department_df["department_id"]
).all()

assert journal_df["entry_date"].between(
    "2025-04-01", "2026-03-31"
).all()

# ------------------------------------------------------------
# 9. SAVE CSV FILES
# ------------------------------------------------------------

account_df.to_csv(
    OUTPUT_DIR / "accounts.csv", index=False
)

department_df.to_csv(
    OUTPUT_DIR / "departments.csv", index=False
)

journal_df.to_csv(
    OUTPUT_DIR / "journal_entries.csv", index=False
)

budget_df.to_csv(
    OUTPUT_DIR / "budgets.csv", index=False
)

print("\n========== FILES GENERATED ==========")

for filename in [
    "accounts.csv",
    "departments.csv",
    "journal_entries.csv",
    "budgets.csv"
]:
    file_path = OUTPUT_DIR / filename
    print(filename, "-", file_path.stat().st_size, "bytes")

print("\nFINANCIAL DATA GENERATION COMPLETED SUCCESSFULLY")
