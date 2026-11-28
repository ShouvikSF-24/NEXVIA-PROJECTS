
from pathlib import Path

import json
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

PROCESSED_DIR = ROOT / "data/processed/credit_default"
EDA_DIR = ROOT / "data/outputs/credit_risk_eda"

TRAIN_FILE = PROCESSED_DIR / "credit_train.csv"
TEST_FILE = PROCESSED_DIR / "credit_test.csv"

TARGET = "default payment next month"
N_BINS = 5
SMOOTHING = 0.5

# Variables treated as categorical rather than continuous.
CATEGORICAL_FEATURES = [
    "SEX",
    "EDUCATION",
    "MARRIAGE",
    "PAY_0",
    "PAY_2",
    "PAY_3",
    "PAY_4",
    "PAY_5",
    "PAY_6"
]


def create_bins(train_series, test_series, feature):
    """
    Create bins using training data only.
    Apply the same bin boundaries to testing data.
    """

    if feature in CATEGORICAL_FEATURES:
        train_bins = train_series.astype(str)
        test_bins = test_series.astype(str)

        return train_bins, test_bins, None

    _, edges = pd.qcut(
        train_series,
        q=N_BINS,
        retbins=True,
        duplicates="drop"
    )

    edges = np.unique(edges)

    if len(edges) < 2:
        edges = np.array([
            -np.inf,
            np.inf
        ])
    else:
        edges[0] = -np.inf
        edges[-1] = np.inf

    train_bins = pd.cut(
        train_series,
        bins=edges,
        include_lowest=True
    ).astype(str)

    test_bins = pd.cut(
        test_series,
        bins=edges,
        include_lowest=True
    ).astype(str)

    return train_bins, test_bins, edges.tolist()


def calculate_woe_table(feature, bins, target):
    """
    Calculate Weight of Evidence and Information Value
    using the training dataset.
    """

    temp = pd.DataFrame({
        "Bin": bins,
        "Target": target
    })

    summary = (
        temp.groupby("Bin", observed=False)["Target"]
        .agg(
            Total_Customers="count",
            Defaults="sum"
        )
        .reset_index()
    )

    summary["Non_Defaults"] = (
        summary["Total_Customers"] - summary["Defaults"]
    )

    total_good = summary["Non_Defaults"].sum()
    total_bad = summary["Defaults"].sum()

    number_of_bins = len(summary)

    summary["Good_Distribution"] = (
        (summary["Non_Defaults"] + SMOOTHING)
        / (total_good + SMOOTHING * number_of_bins)
    )

    summary["Bad_Distribution"] = (
        (summary["Defaults"] + SMOOTHING)
        / (total_bad + SMOOTHING * number_of_bins)
    )

    summary["WoE"] = np.log(
        summary["Good_Distribution"]
        / summary["Bad_Distribution"]
    )

    summary["IV"] = (
        summary["Good_Distribution"]
        - summary["Bad_Distribution"]
    ) * summary["WoE"]

    summary.insert(0, "Feature", feature)

    return summary


def main():

    print("=" * 70)
    print("DA-04 CREDIT RISK - WEIGHT OF EVIDENCE AND INFORMATION VALUE")
    print("=" * 70)

    if not TRAIN_FILE.exists() or not TEST_FILE.exists():
        raise FileNotFoundError(
            "Training or testing dataset missing. "
            "Run prepare_credit_data.py first."
        )

    train_df = pd.read_csv(TRAIN_FILE)
    test_df = pd.read_csv(TEST_FILE)

    print("\n1. DATASET LOADED")
    print("Training records:", len(train_df))
    print("Testing records:", len(test_df))

    features = [
        column for column in train_df.columns
        if column != TARGET
    ]

    if features != [
        column for column in test_df.columns
        if column != TARGET
    ]:
        raise ValueError("Training and testing features do not match.")

    woe_train = pd.DataFrame(index=train_df.index)
    woe_test = pd.DataFrame(index=test_df.index)

    woe_train[TARGET] = train_df[TARGET]
    woe_test[TARGET] = test_df[TARGET]

    all_details = []
    iv_records = []
    binning_metadata = {}

    print("\n2. CALCULATING WoE AND IV")

    for feature in features:

        train_bins, test_bins, edges = create_bins(
            train_df[feature],
            test_df[feature],
            feature
        )

        woe_table = calculate_woe_table(
            feature,
            train_bins,
            train_df[TARGET]
        )

        mapping = dict(
            zip(
                woe_table["Bin"],
                woe_table["WoE"]
            )
        )

        woe_train[feature] = (
            train_bins.map(mapping).astype(float)
        )

        woe_test[feature] = (
            test_bins.map(mapping).fillna(0).astype(float)
        )

        feature_iv = woe_table["IV"].sum()

        iv_records.append({
            "Feature": feature,
            "Information_Value": feature_iv
        })

        all_details.append(woe_table)

        binning_metadata[feature] = {
            "categorical": feature in CATEGORICAL_FEATURES,
            "edges": edges,
            "woe_mapping": {
                str(key): float(value)
                for key, value in mapping.items()
            }
        }

        print(
            f"{feature:<18} IV = {feature_iv:.6f}"
        )

    # 3. Combine results
    iv_summary = pd.DataFrame(iv_records)

    iv_summary = iv_summary.sort_values(
        "Information_Value",
        ascending=False
    ).reset_index(drop=True)

    details_df = pd.concat(
        all_details,
        ignore_index=True
    )

    # 4. Interpret IV values
    def interpret_iv(value):
        if value < 0.02:
            return "Not useful"
        elif value < 0.10:
            return "Weak"
        elif value < 0.30:
            return "Medium"
        elif value < 0.50:
            return "Strong"
        else:
            return "Suspicious - investigate"

    iv_summary["Interpretation"] = (
        iv_summary["Information_Value"]
        .apply(interpret_iv)
    )

    # 5. Export results
    EDA_DIR.mkdir(parents=True, exist_ok=True)

    woe_train.to_csv(
        PROCESSED_DIR / "woe_train.csv",
        index=False
    )

    woe_test.to_csv(
        PROCESSED_DIR / "woe_test.csv",
        index=False
    )

    iv_summary.to_csv(
        EDA_DIR / "woe_iv_summary.csv",
        index=False
    )

    details_df.to_csv(
        EDA_DIR / "woe_iv_details.csv",
        index=False
    )

    with open(
        EDA_DIR / "woe_binning_metadata.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            binning_metadata,
            file,
            indent=4
        )

    # 6. Display results
    print("\n3. FEATURE INFORMATION VALUE RANKING")
    print(
        iv_summary.to_string(
            index=False,
            formatters={
                "Information_Value": "{:.6f}".format
            }
        )
    )

    print("\n4. TRANSFORMED DATASET DIMENSIONS")
    print("WoE training:", woe_train.shape)
    print("WoE testing:", woe_test.shape)

    print("\n5. OUTPUT FILES")
    print("Training:", PROCESSED_DIR / "woe_train.csv")
    print("Testing:", PROCESSED_DIR / "woe_test.csv")
    print("IV summary:", EDA_DIR / "woe_iv_summary.csv")
    print("WoE details:", EDA_DIR / "woe_iv_details.csv")
    print("Binning metadata:", EDA_DIR / "woe_binning_metadata.json")

    print("\nWoE AND IV CALCULATION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
