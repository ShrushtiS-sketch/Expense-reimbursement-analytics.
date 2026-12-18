# =====================================================
# PROJECT: Expense & Reimbursement Analytics System
# PURPOSE: Inspect CSV schemas before SQL ingestion
# =====================================================

from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "benchmark_1m"

OUTPUT_DIR = ROOT / "docs" / "source_metadata"

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

source_files = {
    "employees": "employees.csv",
    "departments": "departments.csv",
    "categories": "categories.csv",
    "vendors": "vendors.csv",
    "dates": "dates.csv",
    "budgets": "budgets.csv",
    "claims": "claims_001.csv",
    "reimbursements": "reimbursements_001.csv",
    "anomaly_labels": "anomaly_labels_001.csv"
}

records = []

for table, filename in source_files.items():

    path = DATA_DIR / filename

    if not path.exists():

        raise FileNotFoundError(path)

    df = pd.read_csv(
        path,
        nrows=10000
    )

    print("\n" + "=" * 60)

    print("TABLE:", table.upper())

    print("=" * 60)

    print("\nColumn names:")

    print(df.columns.tolist())

    print("\nData types:")

    print(df.dtypes)

    print("\nSample records:")

    print(df.head(3).to_string(index=False))

    for column in df.columns:

        values = df[column].dropna()

        sample_values = (
            values.astype(str)
            .unique()[:3]
            .tolist()
        )

        max_length = (
            int(values.astype(str).str.len().max())
            if not values.empty
            else 0
        )

        records.append({
            "table_name": table,
            "column_name": column,
            "pandas_dtype": str(df[column].dtype),
            "sample_missing_count": int(
                df[column].isna().sum()
            ),
            "sample_max_length": max_length,
            "sample_values": " | ".join(sample_values)
        })

schema = pd.DataFrame(records)

schema.to_csv(
    OUTPUT_DIR / "source_schema.csv",
    index=False
)

print("\nSOURCE SCHEMA INSPECTION COMPLETED")

print("Metadata saved in:", OUTPUT_DIR)