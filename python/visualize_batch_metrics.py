from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = ROOT / "docs" / "data_validation"

df = pd.read_csv(
    OUTPUT_DIR / "file_summary.csv"
)

# Chart 1: Batch row counts

plt.figure(figsize=(12, 5))

plt.bar(
    df["file_name"],
    df["rows"]
)

plt.title("Expense Claims per Batch")
plt.xlabel("CSV Batch")
plt.ylabel("Number of Claims")
plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "batch_row_counts.png",
    dpi=150
)

plt.close()

# Chart 2: Batch storage size

plt.figure(figsize=(12, 5))

plt.bar(
    df["file_name"],
    df["size_mb"]
)

plt.title("Storage Size per Claim Batch")
plt.xlabel("CSV Batch")
plt.ylabel("File Size (MB)")
plt.xticks(rotation=45)

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "batch_storage.png",
    dpi=150
)

plt.close()

print("Performance charts saved successfully")