# Nexvia Data Analytics Projects

A portfolio of two end-to-end Data Analytics projects developed as part of the Nexvia project program.

This repository contains two independent projects, maintained in separate Git branches.

## Repository Navigation

| Project | Branch | Description |
|---|---|---|
| DA-03 | `DA-03` | Retail and Supply Chain Control Tower — SupplyPulse |
| DA-04 | `DA-04` | Financial Analytics and Risk Reporting System |

**Project branches:**
- [DA-03 – SupplyPulse](https://github.com/ShouvikSF-24/NEXVIA-PROJECTS/tree/DA-03)
- [DA-04 – Financial Analytics](https://github.com/ShouvikSF-24/NEXVIA-PROJECTS/tree/DA-04)

---

# DA-03: SupplyPulse
### Retail and Supply Chain Control Tower

SupplyPulse is a centralized analytics solution designed to monitor retail sales, inventory health, supplier performance, demand forecasts, and operational anomalies.

### Key Features

- Python-based data extraction and transformation.
- PostgreSQL staging, core, and analytics layers.
- SQL analytics views for sales, inventory, customers, and suppliers.
- Business KPI reporting and monthly sales analysis.
- Prophet-based demand forecasting and benchmark evaluation.
- Inventory replenishment and stock-risk analysis.
- Supplier delivery and performance analysis.
- Demand and supplier anomaly detection.
- Slack and email alert integration.
- Streamlit and Apache Superset dashboards.
- Apache Airflow workflow orchestration.

### Technology Stack

Python, Pandas, NumPy, PostgreSQL, Prophet, Apache Airflow, Streamlit, Apache Superset, Docker, Docker Compose, and Pytest.

### Architecture Overview

Data Sources → Python ETL → PostgreSQL → SQL Analytics → Forecasting and Anomaly Detection → Airflow Orchestration → Dashboards and Alerts.

### Verified Testing Evidence

- 44 automated tests passed.
- Two Airflow workflows registered.
- Successful monthly forecasting DAG execution.
- Successful hourly monitoring DAG executions.
- Docker Airflow and PostgreSQL services verified.
- Streamlit and Superset dashboard screenshots included.

### Project Documentation

Refer to the `README.md`, `docs/`, `sql/`, `airflow/`, `src/`, and `reports/evidence/` directories in the DA-03 branch.

[View DA-03 Source Code and Documentation](https://github.com/ShouvikSF-24/NEXVIA-PROJECTS/tree/DA-03)

---

# DA-04: Financial Analytics and Risk Reporting System

An end-to-end financial analytics and credit risk reporting solution developed to analyze organizational financial performance, budget variances, and customer credit risk.

**Organization:** FinCore Technologies Pvt. Ltd.
**Financial Year:** April 2025 – March 2026
**Currency:** Indian Rupee (INR)

### Key Features

- Synthetic financial dataset generation.
- PostgreSQL financial database with dedicated finance, reporting, and risk schemas.
- Profit and Loss and Balance Sheet reporting.
- Trial balance and budget-versus-actual analysis.
- Department-level financial variance reporting.
- Excel financial analytics with Power Pivot data modeling.
- Credit risk analysis using the UCI Default of Credit Card Clients dataset.
- Weight of Evidence (WoE) and Information Value (IV) analysis.
- Logistic Regression credit risk modeling.
- Customer credit scorecard generation and validation.
- Interactive financial analytics and credit risk HTML dashboards.

### Technology Stack

Python, Pandas, NumPy, Scikit-learn, PostgreSQL 16, SQLAlchemy, Microsoft Excel, Power Pivot, HTML, CSS, JavaScript, Git, and GitHub.

### Architecture Overview

Financial and Credit Data → Python Data Processing → PostgreSQL and Analytical Models → Financial Reporting and Credit Risk Scorecard → Excel Analytics and HTML Dashboards.

### Financial Analytics

The financial database includes:

- 4 finance tables.
- 400 financial records.
- 6 reporting views.
- Profit and Loss summaries.
- Balance Sheet reporting.
- Budget-versus-actual comparisons.
- Department-level variance analysis.

The Excel financial analytics workbook includes four Power Pivot tables and three verified model relationships.

### Credit Risk Analytics

Dataset: UCI Default of Credit Card Clients.

- 30,000 original records.
- 23 features used.
- 24,000 training records.
- 6,000 testing records.
- WoE and IV-based feature analysis.
- Logistic Regression classification.
- Credit scorecard and risk category validation.

### Model Performance

| Metric | Result |
|---|---:|
| Accuracy | 76.62% |
| Precision | 47.61% |
| Recall | 57.05% |
| F1-score | 51.90% |
| ROC-AUC | 0.7658 |
| PR-AUC | 0.5351 |

The credit risk model is an academic demonstration and is not intended for production lending decisions. Its predicted risk estimates should not be interpreted as calibrated real-world default probabilities.

### Project Documentation

For setup prerequisites, database initialization, financial CSV loading, report generation, credit-risk model execution, and verification commands, follow the dedicated guide:

[DA-04 Setup and Execution Guide](docs/DA04-project-README.md)

The branch also contains the `database/`, `src/`, `models/`, `dashboards/`, `tests/`, and `evidence/` directories.

[View DA-04 Source Code and Documentation](https://github.com/ShouvikSF-24/NEXVIA-PROJECTS/tree/DA-04)

---

# Repository Structure

This repository maintains two independent Git branches rather than placing both projects inside separate folders.

| Git Branch | Project | Main Directories |
|---|---|---|
| `DA-03` | SupplyPulse | airflow, app, data, docs, models, reports, sql, src, tests |
| `DA-04` | Financial Analytics | dashboards, data, database, docs, evidence, models, src, tests |

Each branch contains its own source code, README, configuration, documentation, and project evidence.

To inspect a project, select its corresponding branch from the GitHub branch selector.
# Getting Started

Clone the required project branch independently.

### DA-03

```bash
git clone -b DA-03 https://github.com/ShouvikSF-24/NEXVIA-PROJECTS.git
cd NEXVIA-PROJECTS
pip install -r requirements.txt
```

Refer to the DA-03 README for environment configuration, Docker services, Airflow workflows, and dashboard execution.

### DA-04

```bash
git clone -b DA-04 https://github.com/ShouvikSF-24/NEXVIA-PROJECTS.git
cd NEXVIA-PROJECTS
pip install -r requirements.txt
```

Refer to the DA-04 README and documentation for database setup, financial analytics, Excel reporting, and credit risk pipeline execution.

### Configuration and Security

- Use the provided `.env.example` files where applicable.
- Configure local database credentials and environment variables.
- Never commit passwords, API keys, or private credentials.
- Follow the project-specific documentation before executing workflows.

---

# Project Deliverables

Both branches contain their respective source code, project documentation, database scripts, analytical outputs, and available testing or execution evidence.

The repository is maintained as a public project portfolio for technical review and evaluation.

## Disclaimer

These projects are developed for educational and analytical demonstration purposes. Financial records used in DA-04 are synthetic. Predictive outputs and analytical models should not be treated as professional financial or lending advice.

---

**Repository:** [ShouvikSF-24/NEXVIA-PROJECTS](https://github.com/ShouvikSF-24/NEXVIA-PROJECTS)

**Projects:** DA-03 SupplyPulse | DA-04 Financial Analytics and Risk Reporting System
