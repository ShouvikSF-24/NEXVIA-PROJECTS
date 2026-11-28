
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from sklearn.model_selection import train_test_split


ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = ROOT / "data/raw/credit_default/credit_card_default.xls"

PROCESSED_DIR = ROOT / "data/processed/credit_default"
OUTPUT_DIR = ROOT / "data/outputs"
EDA_DIR = OUTPUT_DIR / "credit_risk_eda"

TARGET = "default payment next month"
RANDOM_STATE = 42
TEST_SIZE = 0.20


def main():
    print("=" * 65)
    print("DA-04 CREDIT RISK - DATA PREPROCESSING AND EDA")
    print("=" * 65)

    # 1. Validate source dataset
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Credit dataset not found: {DATA_FILE}"
        )

    df = pd.read_excel(
        DATA_FILE,
        sheet_name="Data",
        header=1
    )

    df.columns = df.columns.str.strip()

    print("\n1. ORIGINAL DATASET")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    if TARGET not in df.columns:
        raise ValueError(f"Target column missing: {TARGET}")

    # 2. Validate data quality
    print("\n2. DATA QUALITY CHECKS")

    missing_before = int(df.isnull().sum().sum())
    duplicates_before = int(df.duplicated().sum())

    print("Missing values:", missing_before)
    print("Duplicate rows:", duplicates_before)

    df = df.drop_duplicates().copy()

    # 3. Handle missing numerical values
    numeric_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    for column in numeric_columns:
        if column != TARGET:
            df[column] = df[column].fillna(
                df[column].median()
            )

    if df[TARGET].isnull().any():
        raise ValueError("Target contains missing values.")

    if not set(df[TARGET].unique()).issubset({0, 1}):
        raise ValueError("Target must contain only 0 and 1.")

    df[TARGET] = df[TARGET].astype(int)

    # 4. Remove customer identifier
    if "ID" in df.columns:
        df = df.drop(columns=["ID"])

    print("\n3. CLEANED DATASET")
    print("Rows:", len(df))
    print("Features:", len(df.columns) - 1)
    print("Remaining missing values:", df.isnull().sum().sum())

    # 5. Stratified train/test split
    X = df.drop(columns=[TARGET])
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y
    )

    train_df = X_train.copy()
    train_df[TARGET] = y_train

    test_df = X_test.copy()
    test_df[TARGET] = y_test

    # 6. Create output directories
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    EDA_DIR.mkdir(parents=True, exist_ok=True)

    # 7. Export processed datasets
    df.to_csv(
        PROCESSED_DIR / "credit_default_clean.csv",
        index=False
    )

    train_df.to_csv(
        PROCESSED_DIR / "credit_train.csv",
        index=False
    )

    test_df.to_csv(
        PROCESSED_DIR / "credit_test.csv",
        index=False
    )

    # 8. Target distribution
    target_counts = df[TARGET].value_counts().sort_index()

    target_summary = pd.DataFrame({
        "Default_Status": target_counts.index,
        "Customer_Count": target_counts.values,
        "Percentage": (
            target_counts.values / len(df) * 100
        ).round(2)
    })

    target_summary.to_csv(
        EDA_DIR / "target_distribution.csv",
        index=False
    )

    # 9. Default rate by age
    age_summary = (
        df.groupby("AGE")[TARGET]
        .agg(["count", "mean"])
        .reset_index()
    )

    age_summary.columns = [
        "Age",
        "Customer_Count",
        "Default_Rate"
    ]

    age_summary["Default_Rate"] *= 100

    age_summary.to_csv(
        EDA_DIR / "default_rate_by_age.csv",
        index=False
    )

    # 10. Default rate by credit limit
    df["CREDIT_LIMIT_GROUP"] = pd.cut(
        df["LIMIT_BAL"],
        bins=[0, 50000, 100000, 200000, 500000, float("inf")],
        labels=[
            "Below 50K",
            "50K-100K",
            "100K-200K",
            "200K-500K",
            "Above 500K"
        ],
        include_lowest=True
    )

    limit_summary = (
        df.groupby("CREDIT_LIMIT_GROUP", observed=False)[TARGET]
        .agg(["count", "mean"])
        .reset_index()
    )

    limit_summary.columns = [
        "Credit_Limit_Group",
        "Customer_Count",
        "Default_Rate"
    ]

    limit_summary["Default_Rate"] *= 100

    limit_summary.to_csv(
        EDA_DIR / "default_rate_by_credit_limit.csv",
        index=False
    )

    # 11. Generate visualizations
    plt.figure(figsize=(7, 5))

    plt.bar(
        ["Non-Default", "Default"],
        target_counts.values
    )

    plt.title("Credit Card Default Distribution")
    plt.ylabel("Number of Customers")
    plt.tight_layout()

    plt.savefig(EDA_DIR / "target_distribution.png", dpi=150)
    plt.close()

    plt.figure(figsize=(9, 5))

    df.boxplot(
        column="AGE",
        by=TARGET
    )

    plt.title("Age Distribution by Default Status")
    plt.suptitle("")
    plt.xlabel("Default Status (0 = No, 1 = Yes)")
    plt.ylabel("Age")
    plt.tight_layout()

    plt.savefig(EDA_DIR / "age_by_default.png", dpi=150)
    plt.close()

    plt.figure(figsize=(9, 5))

    plt.bar(
        limit_summary["Credit_Limit_Group"].astype(str),
        limit_summary["Default_Rate"]
    )

    plt.title("Default Rate by Credit Limit")
    plt.xlabel("Credit Limit Group")
    plt.ylabel("Default Rate (%)")
    plt.xticks(rotation=20)
    plt.tight_layout()

    plt.savefig(
        EDA_DIR / "default_rate_by_credit_limit.png",
        dpi=150
    )

    plt.close()

    # 12. Final report
    print("\n4. TRAIN/TEST SPLIT")
    print("Training rows:", len(train_df))
    print("Testing rows:", len(test_df))

    print("\nTraining target distribution:")
    print(train_df[TARGET].value_counts(normalize=True).round(4))

    print("\nTesting target distribution:")
    print(test_df[TARGET].value_counts(normalize=True).round(4))

    print("\n5. TARGET DISTRIBUTION")
    print(target_summary.to_string(index=False))

    print("\n6. DEFAULT RATE BY CREDIT LIMIT")
    print(limit_summary.to_string(index=False))

    print("\n7. GENERATED FILES")
    print("Clean dataset:", PROCESSED_DIR / "credit_default_clean.csv")
    print("Training dataset:", PROCESSED_DIR / "credit_train.csv")
    print("Testing dataset:", PROCESSED_DIR / "credit_test.csv")
    print("EDA outputs:", EDA_DIR)

    print("\nPREPROCESSING AND EDA COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
