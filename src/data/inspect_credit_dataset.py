from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = ROOT / "data/raw/credit_default/credit_card_default.xls"
OUTPUT_FILE = ROOT / "docs/credit_dataset_profile.txt"


def main():
    print("=" * 60)
    print("DA-04 CREDIT RISK DATASET INSPECTION")
    print("=" * 60)

    if not DATA_FILE.exists():
        raise FileNotFoundError(DATA_FILE)

    df = pd.read_excel(DATA_FILE, sheet_name="Data", header=1)

    target = "default payment next month"

    print("\nDATASET DIMENSIONS")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    print("\nCOLUMN NAMES")
    print(df.columns.tolist())

    print("\nMISSING VALUES")
    print(df.isnull().sum())

    print("\nDUPLICATE ROWS")
    print(df.duplicated().sum())

    print("\nDATA TYPES")
    print(df.dtypes)

    print("\nTARGET DISTRIBUTION")
    print(df[target].value_counts().sort_index())

    print("\nTARGET PERCENTAGES")
    print(
        df[target].value_counts(normalize=True)
        .sort_index().mul(100).round(2)
    )

    print("\nFIRST FIVE RECORDS")
    print(df.head())

    print("\nNUMERICAL SUMMARY")
    print(df.describe().round(2))

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write("DA-04 CREDIT DATASET PROFILE\n")
        f.write(f"Rows: {df.shape[0]}\n")
        f.write(f"Columns: {df.shape[1]}\n")
        f.write(f"Missing values:\n{df.isnull().sum()}\n")
        f.write(f"Duplicates: {df.duplicated().sum()}\n")
        f.write(f"Target distribution:\n{df[target].value_counts()}\n")
        f.write(f"\nSummary:\n{df.describe()}\n")

    print("\nPROFILE SAVED:", OUTPUT_FILE)
    print("\nINSPECTION COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
