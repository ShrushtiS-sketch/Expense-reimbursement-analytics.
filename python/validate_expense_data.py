# =====================================================
# EXPENSE & REIMBURSEMENT ANALYTICS SYSTEM
# Large-Scale Dataset Validation
# =====================================================

from pathlib import Path
import json
import time
import math

import pandas as pd

# -----------------------------------------------------
# 1. CONFIGURATION
# -----------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "benchmark_1m"

OUTPUT_DIR = ROOT / "docs" / "data_validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHUNK_SIZE = 50000

GENERATION_SECONDS = 67.4568616

start_time = time.perf_counter()

# -----------------------------------------------------
# 2. READ MANIFEST
# -----------------------------------------------------

with open(
    DATA_DIR / "manifest.json",
    encoding="utf-8"
) as file:

    manifest = json.load(file)

counts = manifest["counts"]

expected_claims = manifest["rows"]

expected_employees = manifest["employees"]

batch_size = manifest["batch_size"]

print("\nDATASET CONFIGURATION")

print("Generator version:",
      manifest["generator_version"])

print("Expected claims:", expected_claims)

print("Expected employees:", expected_employees)

print("Currency:", manifest["currency"])

print("Start date:", manifest["start"])

print("End date:", manifest["end"])

print("Generator validation:",
      manifest["validation"])

# -----------------------------------------------------
# 3. IDENTIFY DATA FILES
# -----------------------------------------------------

claim_files = sorted(
    DATA_DIR.glob("claims_*.csv")
)

reimbursement_files = sorted(
    DATA_DIR.glob("reimbursements_*.csv")
)

label_files = sorted(
    DATA_DIR.glob("anomaly_labels_*.csv")
)

# Load employee master data

employees = pd.read_csv(
    DATA_DIR / "employees.csv",
    dtype={"employee_id": "string"}
)

valid_employees = set(
    employees["employee_id"].dropna()
)

# -----------------------------------------------------
# 4. INITIALISE VALIDATION VARIABLES
# -----------------------------------------------------

total_claims = 0

missing_claim_ids = 0

missing_employee_ids = 0

invalid_employee_ids = 0

duplicate_claim_ids = 0

seen_claim_ids = set()

file_records = []

# -----------------------------------------------------
# 5. VALIDATE CLAIMS IN CHUNKS
# -----------------------------------------------------

for file in claim_files:

    file_rows = 0

    print(f"\nProcessing: {file.name}")

    for chunk in pd.read_csv(
        file,
        chunksize=CHUNK_SIZE,
        usecols=["claim_id", "employee_id"],
        dtype={
            "claim_id": "string",
            "employee_id": "string"
        }
    ):

        file_rows += len(chunk)

        missing_claim_ids += int(
            chunk["claim_id"].isna().sum()
        )

        missing_employee_ids += int(
            chunk["employee_id"].isna().sum()
        )

        invalid_employee_ids += int(
            (
                chunk["employee_id"].notna()
                & ~chunk["employee_id"].isin(
                    valid_employees
                )
            ).sum()
        )

        # Check duplicate IDs across all batches

        ids = chunk["claim_id"].dropna()

        unique_ids = set(ids)

        duplicate_claim_ids += (
            len(ids) - len(unique_ids)
        )

        duplicate_claim_ids += len(
            unique_ids.intersection(seen_claim_ids)
        )

        seen_claim_ids.update(unique_ids)

    total_claims += file_rows

    size_mb = file.stat().st_size / (1024 ** 2)

    file_records.append({
        "file_name": file.name,
        "rows": file_rows,
        "size_mb": round(size_mb, 2)
    })

    print(f"Rows: {file_rows:,}")

    print(f"Size: {size_mb:.2f} MB")

# -----------------------------------------------------
# 6. VALIDATE REIMBURSEMENT RECORDS
# -----------------------------------------------------

total_reimbursements = 0

invalid_reimbursement_references = 0

missing_reimbursement_claim_ids = 0

for file in reimbursement_files:

    for chunk in pd.read_csv(
        file,
        chunksize=CHUNK_SIZE,
        usecols=["claim_id"],
        dtype={"claim_id": "string"}
    ):

        total_reimbursements += len(chunk)

        missing_reimbursement_claim_ids += int(
            chunk["claim_id"].isna().sum()
        )

        invalid_reimbursement_references += int(
            (
                chunk["claim_id"].notna()
                & ~chunk["claim_id"].isin(
                    seen_claim_ids
                )
            ).sum()
        )

# -----------------------------------------------------
# 7. COUNT ANOMALY LABEL RECORDS
# -----------------------------------------------------

total_label_rows = 0

for file in label_files:

    for chunk in pd.read_csv(
        file,
        chunksize=CHUNK_SIZE
    ):

        total_label_rows += len(chunk)

# -----------------------------------------------------
# 8. DATA QUALITY CHECKS
# -----------------------------------------------------

checks = []


def check(name, actual, expected):

    checks.append({
        "check": name,
        "actual": actual,
        "expected": expected,
        "result": (
            "PASS"
            if actual == expected
            else "FAIL"
        )
    })


check(
    "Total claim rows",
    total_claims,
    expected_claims
)

check(
    "Manifest claim count",
    total_claims,
    counts["claims"]
)

check(
    "Total employees",
    len(employees),
    expected_employees
)

check(
    "Duplicate employee IDs",
    int(employees["employee_id"].duplicated().sum()),
    0
)

check(
    "Missing employee master IDs",
    int(employees["employee_id"].isna().sum()),
    0
)

check(
    "Claim file count",
    len(claim_files),
    math.ceil(expected_claims / batch_size)
)

check(
    "Duplicate claim IDs",
    duplicate_claim_ids,
    0
)

check(
    "Missing claim IDs",
    missing_claim_ids,
    0
)

check(
    "Missing claim employee IDs",
    missing_employee_ids,
    0
)

check(
    "Invalid employee references",
    invalid_employee_ids,
    0
)

check(
    "Reimbursement row count",
    total_reimbursements,
    counts["reimbursements"]
)

check(
    "Missing reimbursement claim IDs",
    missing_reimbursement_claim_ids,
    0
)

check(
    "Invalid reimbursement references",
    invalid_reimbursement_references,
    0
)

# Validate manifest reconciliation

check(
    "Manifest approval reconciliation",
    counts["approved"]
    + counts["rejected"]
    + counts["pending"],
    expected_claims
)

check(
    "Manifest payment reconciliation",
    counts["paid"]
    + counts["awaiting_payment"],
    counts["reimbursements"]
)

check(
    "Manifest generator validation",
    manifest["validation"],
    "passed"
)

# Validate individual batch row counts

for index, record in enumerate(file_records):

    expected_batch_rows = min(
        batch_size,
        expected_claims - index * batch_size
    )

    check(
        record["file_name"] + " row count",
        record["rows"],
        expected_batch_rows
    )

# -----------------------------------------------------
# 9. PERFORMANCE CALCULATIONS
# -----------------------------------------------------

total_bytes = sum(
    file.stat().st_size
    for file in DATA_DIR.rglob("*")
    if file.is_file()
)

total_mb = total_bytes / (1024 ** 2)

total_gb = total_bytes / (1024 ** 3)

validation_seconds = (
    time.perf_counter() - start_time
)

summary = {
    "generator_version": manifest["generator_version"],
    "total_claims": total_claims,
    "total_employees": len(employees),
    "total_reimbursements": total_reimbursements,
    "total_label_rows": total_label_rows,
    "claim_files": len(claim_files),
    "dataset_size_mb": round(total_mb, 2),
    "dataset_size_gb": round(total_gb, 3),
    "generation_seconds": round(
        GENERATION_SECONDS, 2
    ),
    "validation_seconds": round(
        validation_seconds, 2
    ),
    "claims_per_second": round(
        total_claims / GENERATION_SECONDS, 2
    ),
    "estimated_10m_size_gb": round(
        total_gb * 10000000 / total_claims, 3
    ),
    "estimated_10m_generation_minutes": round(
        GENERATION_SECONDS
        * 10000000
        / total_claims
        / 60,
        2
    )
}

# -----------------------------------------------------
# 10. SAVE VALIDATION REPORTS
# -----------------------------------------------------

validation = pd.DataFrame(checks)

file_summary = pd.DataFrame(file_records)

validation.to_csv(
    OUTPUT_DIR / "validation_results.csv",
    index=False
)

file_summary.to_csv(
    OUTPUT_DIR / "file_summary.csv",
    index=False
)

with open(
    OUTPUT_DIR / "performance_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(summary, file, indent=4)

# -----------------------------------------------------
# 11. DISPLAY FINAL RESULTS
# -----------------------------------------------------

print("\n" + "=" * 60)

print("DATA QUALITY VALIDATION REPORT")

print("=" * 60)

print(validation.to_string(index=False))

print("\nPERFORMANCE SUMMARY")

for name, value in summary.items():

    print(f"{name}: {value}")

if (validation["result"] == "FAIL").any():

    raise ValueError(
        "Validation failed. Review the report."
    )

print("\nALL IMPLEMENTED VALIDATION CHECKS PASSED")

print("Reports saved in:", OUTPUT_DIR)