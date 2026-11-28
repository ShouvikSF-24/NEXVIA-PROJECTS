
from pathlib import Path

import json
import joblib
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = ROOT / "data/processed/credit_default"
MODEL_DIR = ROOT / "models/credit_risk"
OUTPUT_DIR = ROOT / "data/outputs/credit_risk_model"

TEST_FILE = PROCESSED_DIR / "woe_test.csv"
MODEL_FILE = MODEL_DIR / "logistic_regression_model.joblib"
FEATURES_FILE = MODEL_DIR / "model_features.json"

TARGET = "default payment next month"

BASE_SCORE = 600
FACTOR = 50

LOW_RISK_LIMIT = 0.15
MEDIUM_RISK_LIMIT = 0.35


def assign_risk_category(probability):

    if probability < LOW_RISK_LIMIT:
        return "Low"

    elif probability < MEDIUM_RISK_LIMIT:
        return "Medium"

    return "High"


def main():

    print("=" * 70)
    print("DA-04 CREDIT RISK - CUSTOMER SCORECARD")
    print("=" * 70)

    # 1. Validate input files
    required_files = [
        TEST_FILE,
        MODEL_FILE,
        FEATURES_FILE
    ]

    for file in required_files:
        if not file.exists():
            raise FileNotFoundError(file)

    # 2. Load model and test dataset
    model = joblib.load(MODEL_FILE)
    df = pd.read_csv(TEST_FILE)

    with open(FEATURES_FILE, "r", encoding="utf-8") as file:
        features = json.load(file)

    if features != [
        column for column in df.columns
        if column != TARGET
    ]:
        raise ValueError("Scorecard features do not match model features.")

    X = df[features]

    if not np.isfinite(X.to_numpy()).all():
        raise ValueError("Test dataset contains invalid values.")

    print("\n1. INPUT INFORMATION")
    print("Customers:", len(df))
    print("Model features:", len(features))

    # 3. Predict default probability
    probabilities = model.predict_proba(X)[:, 1]
    predictions = model.predict(X)

    # 4. Calculate model log-odds
    log_odds = model.decision_function(X)

    # 5. Calculate customer scores
    raw_scores = BASE_SCORE - FACTOR * log_odds

    final_scores = np.clip(
        raw_scores,
        300,
        850
    ).round().astype(int)

    risk_categories = [
        assign_risk_category(probability)
        for probability in probabilities
    ]

    # 6. Generate anonymized customer references
    customer_references = [
        f"TEST-{number:05d}"
        for number in range(1, len(df) + 1)
    ]

    scorecard = pd.DataFrame({
        "Customer_Reference": customer_references,
        "Default_Probability": probabilities.round(6),
        "Predicted_Default": predictions,
        "Credit_Risk_Score": final_scores,
        "Raw_Credit_Score": raw_scores.round(2),
        "Risk_Category": risk_categories
    })

    # 7. Calculate individual feature contributions
    base_points = BASE_SCORE - FACTOR * model.intercept_[0]

    contributions = -FACTOR * (
        X.to_numpy() * model.coef_[0]
    )

    contribution_df = pd.DataFrame(
        contributions,
        columns=[f"{feature}_Points" for feature in features]
    )

    contribution_df.insert(
        0,
        "Customer_Reference",
        customer_references
    )

    # 8. Identify top three adverse feature contributions
    top_risk_factors = []

    for row in contributions:

        adverse_indices = np.argsort(row)[:3]

        factors = [
            features[index]
            for index in adverse_indices
            if row[index] < 0
        ]

        top_risk_factors.append(
            ", ".join(factors) if factors else "No adverse contributions"
        )

    scorecard["Top_Risk_Factors"] = top_risk_factors

    # 9. Risk category summary
    summary = (
        scorecard.groupby("Risk_Category")
        .agg(
            Customer_Count=("Customer_Reference", "count"),
            Average_Score=("Credit_Risk_Score", "mean"),
            Average_Default_Risk=("Default_Probability", "mean")
        )
        .reindex(["Low", "Medium", "High"])
        .reset_index()
    )

    summary["Customer_Percentage"] = (
        summary["Customer_Count"] / len(scorecard) * 100
    ).round(2)

    summary["Average_Score"] = (
        summary["Average_Score"].round(2)
    )

    summary["Average_Default_Risk"] = (
        summary["Average_Default_Risk"] * 100
    ).round(2)

    # 10. Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 11. Export customer scorecard
    scorecard.to_csv(
        OUTPUT_DIR / "customer_credit_scorecard.csv",
        index=False
    )

    # 12. Export feature contributions
    contribution_df.to_csv(
        OUTPUT_DIR / "scorecard_feature_contributions.csv",
        index=False
    )

    # 13. Export category summary
    summary.to_csv(
        OUTPUT_DIR / "risk_category_summary.csv",
        index=False
    )

    # 14. Export scorecard methodology
    methodology = f"""
DA-04 FINANCIAL ANALYTICS AND RISK REPORTING SYSTEM

CUSTOMER CREDIT RISK SCORECARD

Model:
Logistic Regression trained on WoE-transformed credit data.

Score calculation:
Score = {BASE_SCORE} - {FACTOR} * Log Odds of Default

Default probability:
Generated using the trained Logistic Regression model.

Score range:
300 to 850.

Risk categories:
Low Risk: Default risk below {LOW_RISK_LIMIT * 100:.0f}%.
Medium Risk: Default risk from {LOW_RISK_LIMIT * 100:.0f}% to below {MEDIUM_RISK_LIMIT * 100:.0f}%.
High Risk: Default risk of {MEDIUM_RISK_LIMIT * 100:.0f}% or higher.

Customer references:
Anonymized testing record references, not original customer IDs.

Important limitations:
Risk thresholds are illustrative.
Model probabilities are not calibrated.
Scores are intended for academic demonstration.
They must not be used as standalone lending decisions.
Scores are clipped to the range 300 to 850.

Base score before clipping:
{base_points:.4f}
"""

    with open(
        OUTPUT_DIR / "scorecard_methodology.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(methodology.strip())

    # 15. Plot risk category distribution
    plt.figure(figsize=(7, 5))

    plt.bar(
        summary["Risk_Category"],
        summary["Customer_Count"]
    )

    plt.title("Customer Credit Risk Category Distribution")
    plt.xlabel("Risk Category")
    plt.ylabel("Number of Customers")
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "risk_category_distribution.png",
        dpi=150
    )

    plt.close()

    # 16. Display results
    print("\n2. CUSTOMER SCORECARD SUMMARY")
    print("Total customers:", len(scorecard))

    print("\n3. RISK CATEGORY DISTRIBUTION")
    print(summary.to_string(index=False))

    print("\n4. SCORE STATISTICS")
    print(scorecard["Credit_Risk_Score"].describe().round(2))

    print("\n5. SAMPLE CUSTOMER SCORES")
    print(scorecard.head(10).to_string(index=False))

    print("\n6. GENERATED OUTPUTS")
    print("Customer scorecard:", OUTPUT_DIR / "customer_credit_scorecard.csv")
    print("Feature contributions:", OUTPUT_DIR / "scorecard_feature_contributions.csv")
    print("Risk summary:", OUTPUT_DIR / "risk_category_summary.csv")
    print("Methodology:", OUTPUT_DIR / "scorecard_methodology.txt")

    print("\nCUSTOMER CREDIT SCORECARD GENERATED SUCCESSFULLY")


if __name__ == "__main__":
    main()
