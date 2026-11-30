# DA-04: Financial Analytics and Risk Reporting System

**Organization:** FinCore Technologies Pvt. Ltd.  
**Project Domain:** Data Analytics and Financial Risk Management  
**Financial Year:** April 2025 – March 2026  
**Currency:** Indian Rupee (INR)  
**Status:** Core project deliverables completed

## 1. Project Overview

The Financial Analytics and Risk Reporting System is an end-to-end data analytics project designed to analyze organizational financial performance, monitor budget variances, and evaluate customer credit risk.

The system combines Python-based data processing and machine learning, PostgreSQL financial reporting, Excel-based financial analysis, and interactive HTML dashboards.

The project uses synthetic financial records for FinCore Technologies Pvt. Ltd. and the UCI Default of Credit Card Clients dataset for credit risk analysis.

## 2. Project Objectives

- Generate financial summaries, including Profit and Loss and Balance Sheet reports.
- Compare budgeted and actual expenditure.
- Identify departmental spending variances and financial trends.
- Develop a Logistic Regression-based credit risk model.
- Apply Weight of Evidence (WoE) and Information Value (IV) for feature analysis.
- Generate customer credit scores and risk categories.
- Present financial and risk insights through interactive reporting dashboards.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Visualization | Matplotlib, Seaborn |
| Database | PostgreSQL 16 |
| Database Connectivity | SQLAlchemy, Psycopg |
| Financial Data Storage | CSV |
| Excel Reporting | Microsoft Excel, Power Pivot |
| Reporting and Visualization | Microsoft Excel, Power Pivot, HTML, CSS, JavaScript |
| Development Environment | VS Code |
| Version Control | Git, GitHub |

## 3.1 Solution Architecture

The solution has two connected analytical workstreams:

```mermaid
flowchart TD
    A[Synthetic financial CSV files] --> B[PostgreSQL finance tables]
    S[da04_schema.sql] --> B
    B --> C[PostgreSQL reporting views]
    C --> D[Python reporting export]
    D --> E[Financial dashboard CSV outputs]
    C --> F[Excel workbook builder]
    A --> F
    E --> G[Financial HTML dashboard]
    F --> H[Excel and Power Pivot workbook]

    I[UCI credit default XLS] --> J[Credit data preparation]
    J --> K[Train and test datasets]
    K --> L[WoE and IV transformation]
    L --> M[Logistic Regression]
    M --> N[Credit risk scorecard]
    N --> O[Pipeline validation]
    M --> P[Credit risk HTML dashboard]
    N --> P
    O --> P
```

The SQL dump defines database objects; synthetic financial rows are supplied separately in `data/raw/financial/` and loaded into the finance tables. The reporting export reads the PostgreSQL views. The credit-risk pipeline reads the bundled UCI workbook and writes its processed data, model, scorecard, and validation outputs to the repository.

## 4. Project Structure

```text
DA04-Financial-Analytics/
├── data/
│   ├── raw/
│   │   ├── credit_default/
│   │   └── financial/
│   ├── processed/
│   │   └── credit_default/
│   └── outputs/
│       ├── credit_risk_eda/
│       ├── credit_risk_model/
│       └── financial_dashboard/
├── database/
│   └── schema/
├── dashboards/
│   ├── excel/
│   └── html/
├── docs/
├── evidence/
├── models/
│   └── credit_risk/
├── src/
│   ├── data/
│   ├── reporting/
│   └── risk/
├── tests/
├── requirements.txt
└── README.md
```

## 5. Financial Analytics Module

The financial analytics module uses synthetic accounting records representing the company's financial transactions for FY 2025–26.

### Data Generated

- 17 chart of accounts records
- 5 department records
- 159 journal entries
- 318 journal lines
- 60 monthly budget records

### Database

Financial records are stored in PostgreSQL under the `finance` schema.

The `reporting` schema contains the following analytical views:

| View | Purpose |
|---|---|
| `vw_trial_balance` | Debit and credit balance analysis |
| `vw_profit_loss` | Detailed income and expenditure |
| `vw_profit_loss_summary` | Financial performance summary |
| `vw_balance_sheet` | Assets, liabilities, and equity |
| `vw_budget_vs_actual` | Budget and actual comparison |
| `vw_department_variance` | Department-level expenditure analysis |

### Verified Financial Results

| Metric | Result |
|---|---:|
| Total Revenue | ₹2,05,20,195.06 |
| Total Expenses | ₹2,10,53,020.91 |
| Net Loss | ₹5,32,825.85 |
| Net Profit Margin | -2.60% |
| Budget | ₹2,05,05,477.89 |
| Actual Expenses | ₹2,10,53,020.91 |
| Unfavorable Budget Variance | ₹5,47,543.02 |

The balance sheet has been validated, with total assets matching total liabilities and equity.

## 6. Credit Risk Analytics Module

The credit risk module uses the UCI Default of Credit Card Clients dataset.

### Dataset Information

- Original records: 30,000
- Features used: 23
- Missing values: 0
- Duplicate records: 0
- Training records: 24,000
- Testing records: 6,000

### Processing Workflow

1. Dataset inspection and preprocessing.
2. Stratified training and testing split.
3. Exploratory Data Analysis.
4. Weight of Evidence transformation.
5. Information Value calculation.
6. Logistic Regression model training.
7. Model performance evaluation.
8. Customer credit score generation.
9. Risk categorization and validation.

### Model Performance

| Metric | Result |
|---|---:|
| Accuracy | 76.62% |
| Precision | 47.61% |
| Recall | 57.05% |
| F1-score | 51.90% |
| ROC-AUC | 0.7658 |
| PR-AUC | 0.5351 |

### Credit Scorecard

Customer scores are generated on an illustrative scale of 300–850.

| Risk Category | Model Risk Threshold |
|---|---|
| Low Risk | Below 15% |
| Medium Risk | 15% to below 35% |
| High Risk | 35% and above |

The scorecard and risk category outputs are validated against the held-out test dataset.

**Important:** The model is an academic demonstration, not a production lending decision system. Because class weighting is used, its predicted risk estimates should not be interpreted as calibrated real-world default probabilities.

## 7. Running the Credit Risk Pipeline

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Run the following modules in sequence:

```powershell
python -m src.risk.prepare_credit_data
python -m src.risk.calculate_woe_iv
python -m src.risk.train_credit_model
python -m src.risk.generate_credit_scorecard
python -m src.risk.validate_credit_risk_pipeline
```

The generated processed datasets, model artifacts, evaluation results, scorecards, and validation reports are stored under `data/processed/`, `data/outputs/`, and `models/`.


## 7.1 Environment Setup (Windows PowerShell)

Run commands from the repository root, `NEXVIA-PROJECTS`, after cloning the `DA-04` branch.

```powershell
git clone -b DA-04 https://github.com/ShouvikSF-24/NEXVIA-PROJECTS.git
cd NEXVIA-PROJECTS

py -3.10 -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt
```

The project dependencies are listed in the root `requirements.txt`. The credit-risk preprocessing script reads the supplied workbook at `data/raw/credit_default/credit_card_default.xls`; that file is included in this branch.

To confirm the active interpreter and installed dependencies:

```powershell
python --version
pip check
```

## 7.2 Financial Database Setup

The checked-in SQL dump is `database/schema/da04_schema.sql`. It defines the `finance` and `reporting` schemas, finance tables, and reporting views. It does **not** include the financial table rows. The Python reporting scripts expect a PostgreSQL database named `da04_financial_analytics`, accessible inside the Docker container `supplypulse-postgres` as user `supplypulse_user`.

**Important:** Do not recreate or overwrite an existing working DA-04 database. The following is a fresh-environment outline only. First ensure Docker Desktop and the PostgreSQL container are running, and confirm that the target database does not already exist. Create the database using your PostgreSQL administration tool, then restore the schema dump:

```powershell
cmd /c "docker exec -i supplypulse-postgres psql -U supplypulse_user -d da04_financial_analytics < database\\schema\\da04_schema.sql"
```

For a fresh database that needs the synthetic financial rows, generate the CSV source files:

```powershell
python -m src.data.generate_financial_data
```

Copy the generated files into the running PostgreSQL container, then load them into the matching tables. Run the following commands in order:

```powershell
docker cp .\data\raw\financial\accounts.csv supplypulse-postgres:/tmp/da04_accounts.csv
docker cp .\data\raw\financial\departments.csv supplypulse-postgres:/tmp/da04_departments.csv
docker cp .\data\raw\financial\journal_entries.csv supplypulse-postgres:/tmp/da04_journal_entries.csv
docker cp .\data\raw\financial\budgets.csv supplypulse-postgres:/tmp/da04_budgets.csv

docker exec supplypulse-postgres psql -U supplypulse_user -d da04_financial_analytics -c "\copy finance.accounts (account_code, account_name, account_type, normal_balance) FROM '/tmp/da04_accounts.csv' WITH (FORMAT csv, HEADER true)"
docker exec supplypulse-postgres psql -U supplypulse_user -d da04_financial_analytics -c "\copy finance.departments (department_id, department_name) FROM '/tmp/da04_departments.csv' WITH (FORMAT csv, HEADER true)"
docker exec supplypulse-postgres psql -U supplypulse_user -d da04_financial_analytics -c "\copy finance.journal_entries (journal_id, entry_date, department_id, description, account_code, debit, credit) FROM '/tmp/da04_journal_entries.csv' WITH (FORMAT csv, HEADER true)"
docker exec supplypulse-postgres psql -U supplypulse_user -d da04_financial_analytics -c "\copy finance.budgets (budget_id, budget_month, department_id, budget_amount, currency) FROM '/tmp/da04_budgets.csv' WITH (FORMAT csv, HEADER true)"
```

The journal import deliberately omits the generated identity column `line_id`. After loading, verify that the financial tables and reporting views contain data:

```powershell
docker exec supplypulse-postgres psql -U supplypulse_user -d da04_financial_analytics -c "SELECT 'accounts' AS table_name, COUNT(*) FROM finance.accounts UNION ALL SELECT 'departments', COUNT(*) FROM finance.departments UNION ALL SELECT 'journal_entries', COUNT(*) FROM finance.journal_entries UNION ALL SELECT 'budgets', COUNT(*) FROM finance.budgets"
docker exec supplypulse-postgres psql -U supplypulse_user -d da04_financial_analytics -c "SELECT 'vw_profit_loss' AS view_name, COUNT(*) FROM reporting.vw_profit_loss UNION ALL SELECT 'vw_profit_loss_summary', COUNT(*) FROM reporting.vw_profit_loss_summary UNION ALL SELECT 'vw_balance_sheet', COUNT(*) FROM reporting.vw_balance_sheet UNION ALL SELECT 'vw_budget_vs_actual', COUNT(*) FROM reporting.vw_budget_vs_actual UNION ALL SELECT 'vw_department_variance', COUNT(*) FROM reporting.vw_department_variance UNION ALL SELECT 'vw_trial_balance', COUNT(*) FROM reporting.vw_trial_balance"
```

Do not run the generator/import sequence against a database that already contains the DA-04 rows; it is intended for a fresh empty database and would create duplicate data if repeated.

The repository's reporting scripts are hard-coded to the database/container/user values above; they do not read a `.env` file. Do not assume changing `.env` changes those connection settings.

## 7.3 Financial Outputs and Workbook

Once the six PostgreSQL reporting views are populated, export their results:

```powershell
python -m src.reporting.export_financial_dashboard
```

This exports six CSV files to `data/outputs/financial_dashboard/`. The exporter intentionally refuses to overwrite an existing export file. Move or back up existing exports before regenerating them.

Build the Excel workbook:

```powershell
python -m src.reporting.build_financial_workbook
```

The workbook is written to `dashboards/excel/FinCore_Financial_Analytics.xlsx`. The script reads both the financial source CSVs and the PostgreSQL reporting views. Open the workbook in Microsoft Excel to inspect its worksheets and Power Pivot model.

Build the financial HTML dashboard:

```powershell
python -m src.reporting.build_financial_dashboard
```

The output is `dashboards/html/financial_analytics_dashboard.html`. Open that HTML file in a browser. The dashboard builder expects all six financial dashboard CSV exports to exist and refuses to overwrite an existing dashboard file.

## 7.4 Credit Risk Model Outputs and Dashboard

Run the credit-risk pipeline in the exact order shown below. The preprocessing step reads the bundled `.xls` dataset; subsequent steps consume the outputs of the preceding steps.

```powershell
python -m src.risk.prepare_credit_data
python -m src.risk.calculate_woe_iv
python -m src.risk.train_credit_model
python -m src.risk.generate_credit_scorecard
python -m src.risk.validate_credit_risk_pipeline
```

Outputs are written under `data/processed/credit_default/`, `data/outputs/credit_risk_eda/`, `data/outputs/credit_risk_model/`, and `models/credit_risk/`.

Build the credit-risk HTML dashboard after the model, scorecard, and validation outputs exist:

```powershell
python -m src.risk.build_credit_risk_dashboard
```

The dashboard is written to `dashboards/html/credit_risk_dashboard.html`; open it in a browser.

## 7.5 Verification Checklist

From the repository root, verify the key outputs:

```powershell
Test-Path .\.venv\Scripts\python.exe
Test-Path .\data\raw\credit_default\credit_card_default.xls
Test-Path .\data\outputs\financial_dashboard\profit_loss.csv
Test-Path .\data\outputs\financial_dashboard\balance_sheet.csv
Test-Path .\data\outputs\credit_risk_model\model_metrics.json
Test-Path .\data\outputs\credit_risk_model\customer_credit_scorecard.csv
Test-Path .\dashboards\html\financial_analytics_dashboard.html
Test-Path .\dashboards\html\credit_risk_dashboard.html
```

The commands above check file presence only; database correctness and model quality should be checked using the project's validation outputs and documentation.

## 7.6 Common Setup Notes

- **PowerShell activation is blocked:** run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in the current PowerShell window, then activate the environment again.
- **Database connection fails:** confirm Docker Desktop is running, the `supplypulse-postgres` container is healthy, and `da04_financial_analytics` exists with the expected user access.
- **Reporting export says the file already exists:** this is an intentional overwrite guard. Back up or move the existing CSV before running the export again.
- **Dashboard says a source file is missing:** run the upstream export or model pipeline step first, as appropriate.
- **Credit preprocessing cannot find the workbook:** confirm `data/raw/credit_default/credit_card_default.xls` exists in the cloned branch.
- **Existing Excel/HTML outputs:** dashboard scripts may refuse to overwrite existing output files; preserve a copy before rebuilding.

## 7.7 Automated Smoke Tests

The DA-04 branch includes lightweight, database-independent integrity tests under `tests/`. From the repository root, run:

```powershell
python -m unittest discover -s tests -v
```

These tests check the presence of key deliverables, financial P&L arithmetic, balance-sheet equality, saved credit-risk metrics and validation status, scorecard ranges and risk categories, HTML/Excel artifact readability, database schema objects, and dashboard screenshots. They validate the checked-in outputs; they do not recreate the PostgreSQL database or retrain the model.

## 8. Documentation

Additional project documentation is available in the `docs/` directory.

- `credit_dataset_profile.txt` – Dataset inspection and profiling.
- `credit_risk_methodology.md` – Credit risk methodology and implementation.
- `credit_risk_results.md` – Model evaluation and validation results.

## 9. Implementation and Deliverable Status

| Component | Status |
|---|---|
| Synthetic financial data generation | Completed; source CSV files included |
| PostgreSQL finance and reporting schemas | Completed; schema and views included in the SQL dump |
| Financial reporting views | Completed; six views verified |
| Credit dataset preprocessing and EDA | Completed |
| WoE and IV analysis | Completed |
| Logistic Regression model and evaluation | Completed |
| Customer credit scorecard and validation | Completed |
| Excel financial reporting workbook | Completed; Power Pivot model and relationships included |
| Interactive financial analytics HTML dashboard | Completed |
| Interactive credit risk HTML dashboard | Completed |
| Project documentation and run instructions | Included in the `docs/` directory |
| Dashboard and execution evidence | Included in the `evidence/` directory |
| DA-04 deliverable integrity smoke tests | Included under `tests/`; run with Python unittest |

The SQL dump contains database definitions; the synthetic financial rows are supplied separately as CSV files under `data/raw/financial/`. Refer to Section 7.2 for the fresh-database loading procedure.

## 10. Limitations and Future Enhancements

- Evaluate additional classification models.
- Investigate feature importance and high Information Value variables.
- Calibrate predicted credit risk estimates.
- Develop interactive financial and credit risk dashboards.
- Add automated reporting and scheduled data refresh capabilities.

## 11. Disclaimer

This project is developed for educational and analytical demonstration purposes. Financial records are synthetic, and the credit risk model is not intended for actual lending, credit approval, or financial decision-making.
