# DA-04: Financial Analytics and Risk Reporting System

**Organization:** FinCore Technologies Pvt. Ltd.  
**Project Domain:** Data Analytics and Financial Risk Management  
**Financial Year:** April 2025 – March 2026  
**Currency:** Indian Rupee (INR)  
**Status:** Development in Progress

## 1. Project Overview

The Financial Analytics and Risk Reporting System is an end-to-end data analytics project designed to analyze organizational financial performance, monitor budget variances, and evaluate customer credit risk.

The system combines Python-based data processing and machine learning, PostgreSQL financial reporting, Excel-based financial analysis, and Power BI dashboards.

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
| Business Intelligence | Microsoft Power BI |
| Development Environment | VS Code |
| Version Control | Git, GitHub |

## 4. Project Structure

```text
DA04-Financial-Analytics/
│
├── data/
│   ├── raw/
│   │   ├── credit_default/
│   │   └── financial/
│   ├── processed/
│   │   ├── credit_default/
│   │   └── financial/
│   └── outputs/
│
├── database/
│   ├── schema/
│   └── sql/
│
├── dashboards/
│   ├── excel/
│   └── power_bi/
│
├── docs/
│
├── models/
│   └── credit_risk/
│
├── src/
│   ├── data/
│   ├── finance/
│   ├── risk/
│   └── reporting/
│
├── tests/
│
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

## 8. Documentation

Additional project documentation is available in the `docs/` directory.

- `credit_dataset_profile.txt` – Dataset inspection and profiling.
- `credit_risk_methodology.md` – Credit risk methodology and implementation.
- `credit_risk_results.md` – Model evaluation and validation results.

## 9. Current Development Status

| Component | Status |
|---|---|
| Synthetic financial data generation | Completed |
| PostgreSQL financial database | Completed |
| Financial reporting SQL views | Completed |
| Credit dataset preprocessing | Completed |
| EDA and WoE/IV analysis | Completed |
| Logistic Regression model | Completed |
| Customer credit scorecard | Completed |
| Credit risk validation | Completed |
| Project documentation | In Progress |
| Excel financial reporting | Pending |
| Power BI dashboards | Pending |
| Final testing and presentation evidence | Pending |

## 10. Limitations and Future Enhancements

- Evaluate additional classification models.
- Investigate feature importance and high Information Value variables.
- Calibrate predicted credit risk estimates.
- Develop interactive financial and credit risk dashboards.
- Add automated reporting and scheduled data refresh capabilities.

## 11. Disclaimer

This project is developed for educational and analytical demonstration purposes. Financial records are synthetic, and the credit risk model is not intended for actual lending, credit approval, or financial decision-making.
