"""Lightweight, database-independent smoke tests for the DA-04 deliverables.

Run from the repository root:
    python -m unittest discover -s tests -v
"""

import csv
import json
import math
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read_json(relative_path):
    with (ROOT / relative_path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def read_csv(relative_path):
    with (ROOT / relative_path).open(
        "r", encoding="utf-8-sig", newline=""
    ) as handle:
        return list(csv.DictReader(handle))


class TestDA04Deliverables(unittest.TestCase):
    def test_required_project_files_exist(self):
        required = [
            "database/schema/da04_schema.sql",
            "data/raw/credit_default/credit_card_default.xls",
            "data/raw/financial/accounts.csv",
            "data/raw/financial/departments.csv",
            "data/raw/financial/journal_entries.csv",
            "data/raw/financial/budgets.csv",
            "models/credit_risk/logistic_regression_model.joblib",
            "models/credit_risk/model_features.json",
            "dashboards/html/financial_analytics_dashboard.html",
            "dashboards/html/credit_risk_dashboard.html",
            "dashboards/excel/FinCore_Financial_Analytics_Repaired.xlsx",
            "data/outputs/financial_dashboard/profit_loss_summary.csv",
            "data/outputs/financial_dashboard/balance_sheet.csv",
            "data/outputs/financial_dashboard/budget_vs_actual.csv",
            "data/outputs/financial_dashboard/department_variance.csv",
            "data/outputs/financial_dashboard/profit_loss.csv",
            "data/outputs/financial_dashboard/trial_balance.csv",
            "data/outputs/credit_risk_model/model_metrics.json",
            "data/outputs/credit_risk_model/credit_risk_validation_summary.json",
            "data/outputs/credit_risk_model/customer_credit_scorecard.csv",
            "data/outputs/credit_risk_model/customer_scorecard_validation.csv",
        ]
        missing = [path for path in required if not (ROOT / path).is_file()]
        self.assertEqual(missing, [], f"Missing DA-04 deliverables: {missing}")

    def test_database_dump_defines_finance_and_reporting_objects(self):
        sql = (ROOT / "database/schema/da04_schema.sql").read_text(
            encoding="utf-8"
        )
        for statement in (
            "CREATE SCHEMA finance",
            "CREATE SCHEMA reporting",
            "CREATE TABLE finance.accounts",
            "CREATE TABLE finance.budgets",
            "CREATE TABLE finance.departments",
            "CREATE TABLE finance.journal_entries",
            "CREATE VIEW reporting.vw_profit_loss",
            "CREATE VIEW reporting.vw_profit_loss_summary",
            "CREATE VIEW reporting.vw_balance_sheet",
            "CREATE VIEW reporting.vw_budget_vs_actual",
            "CREATE VIEW reporting.vw_department_variance",
            "CREATE VIEW reporting.vw_trial_balance",
        ):
            with self.subTest(statement=statement):
                self.assertIn(statement, sql)

    def test_financial_profit_and_loss_is_arithmetically_consistent(self):
        rows = read_csv("data/outputs/financial_dashboard/profit_loss_summary.csv")
        self.assertEqual(len(rows), 1)
        result = rows[0]
        revenue = float(result["total_revenue"])
        expenses = float(result["total_expenses"])
        net_result = float(result["net_profit_loss"])
        self.assertTrue(math.isclose(
            revenue - expenses, net_result, abs_tol=0.02
        ))

    def test_balance_sheet_assets_equal_liabilities_and_equity(self):
        rows = read_csv("data/outputs/financial_dashboard/balance_sheet.csv")
        self.assertTrue(rows)
        assets = sum(
            float(row["balance_amount"])
            for row in rows
            if row["account_type"] in ("Asset", "Contra Asset")
        )
        liabilities_and_equity = sum(
            float(row["balance_amount"])
            for row in rows
            if row["account_type"] in ("Liability", "Equity")
        )
        self.assertTrue(math.isclose(
            assets, liabilities_and_equity, abs_tol=0.02
        ))

    def test_credit_risk_model_metrics_and_validation_summary(self):
        metrics = read_json("data/outputs/credit_risk_model/model_metrics.json")
        summary = read_json(
            "data/outputs/credit_risk_model/credit_risk_validation_summary.json"
        )
        self.assertEqual(metrics["model"], "Logistic Regression")
        self.assertEqual(metrics["training_records"], 24000)
        self.assertEqual(metrics["testing_records"], 6000)
        self.assertGreaterEqual(metrics["roc_auc"], 0.0)
        self.assertLessEqual(metrics["roc_auc"], 1.0)
        self.assertEqual(summary["pipeline_status"], "PASSED")
        self.assertEqual(summary["test_records"], 6000)
        self.assertEqual(
            sum(summary["risk_categories"].values()), summary["test_records"]
        )

    def test_scorecard_has_valid_scores_probabilities_and_categories(self):
        rows = read_csv(
            "data/outputs/credit_risk_model/customer_credit_scorecard.csv"
        )
        self.assertEqual(len(rows), 6000)
        expected_categories = {"Low", "Medium", "High"}
        observed_categories = set()
        for row in rows:
            score = int(row["Credit_Risk_Score"])
            probability = float(row["Default_Probability"])
            category = row["Risk_Category"]
            self.assertGreaterEqual(score, 300)
            self.assertLessEqual(score, 850)
            self.assertGreaterEqual(probability, 0.0)
            self.assertLessEqual(probability, 1.0)
            self.assertIn(category, expected_categories)
            observed_categories.add(category)
        self.assertTrue(observed_categories)

    def test_html_dashboards_and_excel_workbook_are_readable_artifacts(self):
        for relative_path in (
            "dashboards/html/financial_analytics_dashboard.html",
            "dashboards/html/credit_risk_dashboard.html",
        ):
            path = ROOT / relative_path
            self.assertGreater(path.stat().st_size, 0)
            self.assertIn("<html", path.read_text(
                encoding="utf-8", errors="replace"
            ).lower())

        workbook = (
            ROOT / "dashboards/excel/FinCore_Financial_Analytics_Repaired.xlsx"
        )
        self.assertTrue(zipfile.is_zipfile(workbook))

    def test_dashboard_evidence_screenshots_are_present(self):
        evidence_dir = ROOT / "evidence"
        screenshots = list(evidence_dir.glob("*.png"))
        self.assertGreaterEqual(len(screenshots), 1)


if __name__ == "__main__":
    unittest.main()
