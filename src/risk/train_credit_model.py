
from pathlib import Path
import json

import joblib
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
    roc_curve
)


ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = ROOT / "data/processed/credit_default"
OUTPUT_DIR = ROOT / "data/outputs/credit_risk_model"
MODEL_DIR = ROOT / "models/credit_risk"

TRAIN_FILE = PROCESSED_DIR / "woe_train.csv"
TEST_FILE = PROCESSED_DIR / "woe_test.csv"

TARGET = "default payment next month"
RANDOM_STATE = 42


def main():

    print("=" * 70)
    print("DA-04 CREDIT RISK - LOGISTIC REGRESSION")
    print("=" * 70)

    # 1. Load WoE datasets
    if not TRAIN_FILE.exists() or not TEST_FILE.exists():
        raise FileNotFoundError(
            "WoE datasets missing. Run calculate_woe_iv.py first."
        )

    train_df = pd.read_csv(TRAIN_FILE)
    test_df = pd.read_csv(TEST_FILE)

    features = [
        column for column in train_df.columns
        if column != TARGET
    ]

    if features != [
        column for column in test_df.columns
        if column != TARGET
    ]:
        raise ValueError("Training and testing features do not match.")

    X_train = train_df[features]
    y_train = train_df[TARGET].astype(int)

    X_test = test_df[features]
    y_test = test_df[TARGET].astype(int)

    if not np.isfinite(X_train.to_numpy()).all():
        raise ValueError("Training data contains invalid values.")

    if not np.isfinite(X_test.to_numpy()).all():
        raise ValueError("Testing data contains invalid values.")

    print("\n1. DATASET INFORMATION")
    print("Training records:", len(X_train))
    print("Testing records:", len(X_test))
    print("Features:", len(features))

    # 2. Train Logistic Regression
    print("\n2. TRAINING LOGISTIC REGRESSION")

    model = LogisticRegression(
        class_weight="balanced",
        max_iter=2000,
        solver="lbfgs",
        random_state=RANDOM_STATE
    )

    model.fit(X_train, y_train)

    print("Model training completed.")

    # 3. Generate predictions
    y_pred = model.predict(X_test)
    y_probability = model.predict_proba(X_test)[:, 1]

    # 4. Calculate evaluation metrics
    metrics = {
        "model": "Logistic Regression",
        "training_records": int(len(X_train)),
        "testing_records": int(len(X_test)),
        "features": int(len(features)),
        "class_weight": "balanced",
        "classification_threshold": 0.50,
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "precision": float(
            precision_score(y_test, y_pred, zero_division=0)
        ),
        "recall": float(
            recall_score(y_test, y_pred, zero_division=0)
        ),
        "f1_score": float(
            f1_score(y_test, y_pred, zero_division=0)
        ),
        "roc_auc": float(
            roc_auc_score(y_test, y_probability)
        ),
        "pr_auc": float(
            average_precision_score(y_test, y_probability)
        )
    }

    # 5. Confusion matrix
    cm = confusion_matrix(
        y_test,
        y_pred,
        labels=[0, 1]
    )

    confusion_df = pd.DataFrame(
        cm,
        index=["Actual Non-Default", "Actual Default"],
        columns=["Predicted Non-Default", "Predicted Default"]
    )

    # 6. Classification report
    report = classification_report(
        y_test,
        y_pred,
        target_names=["Non-Default", "Default"],
        zero_division=0
    )

    # 7. ROC curve
    fpr, tpr, thresholds = roc_curve(
        y_test,
        y_probability
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # 8. Save model
    joblib.dump(
        model,
        MODEL_DIR / "logistic_regression_model.joblib"
    )

    with open(
        MODEL_DIR / "model_features.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(features, file, indent=4)

    # 9. Save metrics
    with open(
        OUTPUT_DIR / "model_metrics.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metrics, file, indent=4)

    confusion_df.to_csv(
        OUTPUT_DIR / "confusion_matrix.csv"
    )

    with open(
        OUTPUT_DIR / "classification_report.txt",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(report)

    # 10. Save individual predictions
    predictions_df = pd.DataFrame({
        "Actual_Default": y_test.to_numpy(),
        "Predicted_Default": y_pred,
        "Default_Probability": y_probability
    })

    predictions_df.to_csv(
        OUTPUT_DIR / "test_predictions.csv",
        index=False
    )

    # 11. Save model coefficients
    coefficients_df = pd.DataFrame({
        "Feature": features,
        "Coefficient": model.coef_[0]
    })

    coefficients_df["Absolute_Coefficient"] = (
        coefficients_df["Coefficient"].abs()
    )

    coefficients_df = coefficients_df.sort_values(
        "Absolute_Coefficient",
        ascending=False
    )

    coefficients_df.to_csv(
        OUTPUT_DIR / "model_coefficients.csv",
        index=False
    )

    # 12. Plot ROC curve
    plt.figure(figsize=(7, 5))

    plt.plot(
        fpr,
        tpr,
        label=f"Logistic Regression (AUC = {metrics['roc_auc']:.3f})"
    )

    plt.plot(
        [0, 1],
        [0, 1],
        linestyle="--"
    )

    plt.title("Credit Default Prediction - ROC Curve")
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        OUTPUT_DIR / "roc_curve.png",
        dpi=150
    )

    plt.close()

    # 13. Display results
    print("\n3. MODEL EVALUATION")
    print("-" * 50)

    for metric, value in metrics.items():
        if isinstance(value, float):
            print(f"{metric:<28}: {value:.4f}")
        else:
            print(f"{metric:<28}: {value}")

    print("\n4. CONFUSION MATRIX")
    print(confusion_df)

    print("\n5. CLASSIFICATION REPORT")
    print(report)

    print("\n6. TOP MODEL COEFFICIENTS")
    print(
        coefficients_df.head(10).to_string(index=False)
    )

    print("\n7. SAVED MODEL")
    print(MODEL_DIR / "logistic_regression_model.joblib")

    print("\n8. OUTPUT DIRECTORY")
    print(OUTPUT_DIR)

    print("\nLOGISTIC REGRESSION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
