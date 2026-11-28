
from pathlib import Path
import json

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = ROOT / "data/processed/credit_default"
MODEL_DIR = ROOT / "models/credit_risk"
OUTPUT_DIR = ROOT / "data/outputs/credit_risk_model"

TARGET = "default payment next month"


def main():

    print("=" * 70)
    print("DA-04 CREDIT RISK - PIPELINE VALIDATION")
    print("=" * 70)

    # 1. Verify required files
    required_files = [
        PROCESSED_DIR / "credit_train.csv",
        PROCESSED_DIR / "credit_test.csv",
        PROCESSED_DIR / "woe_train.csv",
        PROCESSED_DIR / "woe_test.csv",
        MODEL_DIR / "logistic_regression_model.joblib",
        MODEL_DIR / "model_features.json",
        OUTPUT_DIR / "model_metrics.json",
        OUTPUT_DIR / "confusion_matrix.csv",
        OUTPUT_DIR / "test_predictions.csv",
        OUTPUT_DIR / "customer_credit_scorecard.csv",
        OUTPUT_DIR / "risk_category_summary.csv"
    ]

    print("\n1. REQUIRED FILE CHECK")

    missing_files = []

    for file in required_files:
        if file.exists() and file.stat().st_size > 0:
            print("[PASS]", file.relative_to(ROOT))
        else:
            print("[FAIL]", file.relative_to(ROOT))
            missing_files.append(str(file))

    if missing_files:
        raise FileNotFoundError(
            "Required project files are missing or empty."
        )

    # 2. Load datasets and outputs
    woe_test = pd.read_csv(
        PROCESSED_DIR / "woe_test.csv"
    )

    predictions = pd.read_csv(
        OUTPUT_DIR / "test_predictions.csv"
    )

    scorecard = pd.read_csv(
        OUTPUT_DIR / "customer_credit_scorecard.csv"
    )

    with open(
        OUTPUT_DIR / "model_metrics.json",
        "r",
        encoding="utf-8"
    ) as file:
        metrics = json.load(file)

    print("\n2. RECORD COUNT VALIDATION")

    counts = {
        "WoE test records": len(woe_test),
        "Prediction records": len(predictions),
        "Scorecard records": len(scorecard)
    }

    for name, count in counts.items():
        print(f"{name}: {count}")

    if len(set(counts.values())) != 1:
        raise ValueError("Test, prediction and scorecard counts differ.")

    if len(scorecard) != 6000:
        raise ValueError("Expected 6000 scorecard records.")

    print("[PASS] All record counts match.")

    # 3. Validate actual target labels
    actual = woe_test[TARGET].astype(int).to_numpy()
    predicted_actual = predictions["Actual_Default"].astype(int).to_numpy()

    if not np.array_equal(actual, predicted_actual):
        raise ValueError("Actual labels do not match test dataset.")

    if not np.array_equal(
        actual,
        scorecard.get("Actual_Default", pd.Series(dtype=int)).to_numpy()
    ):
        # Actual labels are intentionally not stored in the original
        # scorecard, so alignment is checked through the test records.
        print(
            "[INFO] Original scorecard does not contain actual labels. "
            "Creating a separate validation dataset."
        )

    print("[PASS] Test actual labels match prediction records.")

    # 4. Create customer-level validation dataset
    validation = pd.DataFrame({
        "Customer_Reference": scorecard["Customer_Reference"],
        "Actual_Default": actual,
        "Predicted_Default": predictions["Predicted_Default"].astype(int),
        "Default_Probability": predictions["Default_Probability"],
        "Credit_Risk_Score": scorecard["Credit_Risk_Score"],
        "Risk_Category": scorecard["Risk_Category"]
    })

    if not np.array_equal(
        validation["Predicted_Default"].to_numpy(),
        scorecard["Predicted_Default"].to_numpy()
    ):
        raise ValueError("Prediction and scorecard labels differ.")

    if not np.allclose(
        validation["Default_Probability"].to_numpy(),
        scorecard["Default_Probability"].to_numpy()
    ):
        raise ValueError("Prediction and scorecard probabilities differ.")

    # 5. Validate risk scores and probabilities
    if not validation["Credit_Risk_Score"].between(300, 850).all():
        raise ValueError("Credit risk score outside allowed range.")

    if not validation["Default_Probability"].between(0, 1).all():
        raise ValueError("Invalid default probabilities.")

    expected_categories = np.select(
        [
            validation["Default_Probability"] < 0.15,
            validation["Default_Probability"] < 0.35
        ],
        [
            "Low",
            "Medium"
        ],
        default="High"
    )

    if not np.array_equal(
        expected_categories,
        validation["Risk_Category"].to_numpy()
    ):
        raise ValueError("Risk categories do not match methodology.")

    print("\n3. SCORECARD VALIDATION")
    print("[PASS] All credit scores are within 300-850.")
    print("[PASS] All default probabilities are valid.")
    print("[PASS] All risk categories match the defined thresholds.")

    # 6. Actual vs predicted category performance
    category_performance = (
        validation.groupby("Risk_Category")
        .agg(
            Customer_Count=("Customer_Reference", "count"),
            Actual_Defaults=("Actual_Default", "sum"),
            Predicted_Defaults=("Predicted_Default", "sum"),
            Average_Predicted_Risk=("Default_Probability", "mean"),
            Average_Credit_Score=("Credit_Risk_Score", "mean")
        )
        .reindex(["Low", "Medium", "High"])
        .reset_index()
    )

    category_performance["Actual_Default_Rate"] = (
        category_performance["Actual_Defaults"]
        / category_performance["Customer_Count"] * 100
    ).round(2)

    category_performance["Predicted_Default_Rate"] = (
        category_performance["Predicted_Defaults"]
        / category_performance["Customer_Count"] * 100
    ).round(2)

    category_performance["Average_Predicted_Risk"] = (
        category_performance["Average_Predicted_Risk"] * 100
    ).round(2)

    category_performance["Average_Credit_Score"] = (
        category_performance["Average_Credit_Score"]
    ).round(2)

    category_performance["Customer_Percentage"] = (
        category_performance["Customer_Count"]
        / len(validation) * 100
    ).round(2)

    # 7. Save validation outputs
    validation.to_csv(
        OUTPUT_DIR / "customer_scorecard_validation.csv",
        index=False
    )

    category_performance.to_csv(
        OUTPUT_DIR / "risk_category_performance.csv",
        index=False
    )

    summary = {
        "pipeline_status": "PASSED",
        "test_records": int(len(validation)),
        "actual_defaults": int(actual.sum()),
        "actual_non_defaults": int((actual == 0).sum()),
        "roc_auc": metrics["roc_auc"],
        "accuracy": metrics["accuracy"],
        "precision": metrics["precision"],
        "recall": metrics["recall"],
        "f1_score": metrics["f1_score"],
        "risk_categories": {
            row["Risk_Category"]: int(row["Customer_Count"])
            for _, row in category_performance.iterrows()
        }
    }

    with open(
        OUTPUT_DIR / "credit_risk_validation_summary.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(summary, file, indent=4)

    # 8. Final validation report
    print("\n4. ACTUAL VS PREDICTED RISK CATEGORY PERFORMANCE")

    print(
        category_performance.to_string(index=False)
    )

    print("\n5. MODEL PERFORMANCE")
    print("Accuracy:", round(metrics["accuracy"], 4))
    print("ROC-AUC:", round(metrics["roc_auc"], 4))
    print("Precision:", round(metrics["precision"], 4))
    print("Recall:", round(metrics["recall"], 4))
    print("F1-score:", round(metrics["f1_score"], 4))

    print("\n6. GENERATED VALIDATION FILES")
    print("Customer validation:")
    print(OUTPUT_DIR / "customer_scorecard_validation.csv")

    print("Risk category performance:")
    print(OUTPUT_DIR / "risk_category_performance.csv")

    print("Validation summary:")
    print(OUTPUT_DIR / "credit_risk_validation_summary.json")

    print("\nALL CREDIT RISK PIPELINE VALIDATIONS PASSED")


if __name__ == "__main__":
    main()
