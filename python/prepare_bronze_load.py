
# =====================================================
# PROJECT: Expense & Reimbursement Analytics System
# PURPOSE: Prepare automated Bronze layer ingestion
# =====================================================

from pathlib import Path
from collections import defaultdict
import csv
import json
import math


# -----------------------------------------------------
# 1. CONFIGURATION
# -----------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "benchmark_1m"

BRONZE_DIR = ROOT / "sql" / "bronze"

VALIDATION_DIR = ROOT / "sql" / "validation"

METADATA_DIR = ROOT / "docs" / "source_metadata"

for directory in [
    BRONZE_DIR,
    VALIDATION_DIR,
    METADATA_DIR
]:
    directory.mkdir(parents=True, exist_ok=True)


# -----------------------------------------------------
# 2. READ THE V2 MANIFEST
# -----------------------------------------------------

with open(
    DATA_DIR / "manifest.json",
    encoding="utf-8"
) as file:

    manifest = json.load(file)

if manifest["validation"] != "passed":
    raise ValueError(
        "Generator validation has not passed."
    )

if not manifest["labels_included"]:
    raise ValueError(
        "This pipeline expects the anomaly label files."
    )

expected_batches = math.ceil(
    manifest["rows"] / manifest["batch_size"]
)

print("Generator version:", manifest["generator_version"])
print("Expected claims:", manifest["rows"])
print("Expected claim batches:", expected_batches)


# -----------------------------------------------------
# 3. MAP SOURCE FILES TO BRONZE TABLES
# -----------------------------------------------------

source_patterns = {
    "departments": "departments.csv",
    "categories": "categories.csv",
    "employees": "employees.csv",
    "vendors": "vendors.csv",
    "dates": "dates.csv",
    "budgets": "budgets.csv",
    "claims": "claims_*.csv",
    "reimbursements": "reimbursements_*.csv",
    "anomaly_labels": "anomaly_labels_*.csv"
}


# -----------------------------------------------------
# 4. READ AND VALIDATE A CSV FILE
# -----------------------------------------------------

def inspect_csv(path):

    # Identify the line ending from the header.

    with path.open("rb") as file:
        first_line = file.readline()

    if first_line.endswith(b"\r\n"):
        terminator = "0x0d0a"

    elif first_line.endswith(b"\n"):
        terminator = "0x0a"

    else:
        raise ValueError(
            f"Unrecognised line ending: {path.name}"
        )

    # Read one CSV record at a time.

    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.reader(file, strict=True)

        headers = next(reader, None)

        if not headers:
            raise ValueError(
                f"Missing header: {path.name}"
            )

        if any(
            not col.strip() or len(col) > 128
            for col in headers
        ):
            raise ValueError(
                f"Invalid column name: {path.name}"
            )

        if len(headers) != len(
            {col.casefold() for col in headers}
        ):
            raise ValueError(
                f"Duplicate column name: {path.name}"
            )

        row_count = 0

        previous_line = reader.line_num

        for row in reader:

            row_count += 1

            if len(row) != len(headers):
                raise ValueError(
                    f"{path.name}: invalid column count "
                    f"at record {row_count}"
                )

            # The V2 files are expected to use
            # one physical line per CSV record.

            if reader.line_num != previous_line + 1:
                raise ValueError(
                    f"Multiline field detected: {path.name}"
                )

            previous_line = reader.line_num

    return headers, row_count, terminator


# -----------------------------------------------------
# 5. BUILD THE SOURCE INVENTORY
# -----------------------------------------------------

inventory = []

table_totals = defaultdict(int)

for table, pattern in source_patterns.items():

    files = sorted(DATA_DIR.glob(pattern))

    if not files:
        raise FileNotFoundError(
            f"No source files found for {pattern}"
        )

    if table == "claims":

        expected_names = [
            f"claims_{i:03d}.csv"
            for i in range(1, expected_batches + 1)
        ]

        if [file.name for file in files] != expected_names:
            raise ValueError(
                "Unexpected or missing claim batch files."
            )

    reference_headers = None

    for path in files:

        headers, rows, terminator = inspect_csv(path)

        if reference_headers is None:

            reference_headers = headers

        elif headers != reference_headers:

            raise ValueError(
                f"Header mismatch in {path.name}"
            )

        if table == "claims":

            batch_number = int(path.stem.split("_")[-1])

            expected_rows = min(
                manifest["batch_size"],
                manifest["rows"]
                - (batch_number - 1)
                * manifest["batch_size"]
            )

            if rows != expected_rows:
                raise ValueError(
                    f"Incorrect row count: {path.name}"
                )

        inventory.append({
            "load_order": len(inventory) + 1,
            "target_table": table,
            "file_name": path.name,
            "expected_rows": rows,
            "size_bytes": path.stat().st_size,
            "row_terminator": terminator,
            "headers": headers
        })

        table_totals[table] += rows

        print(
            f"{table:20} "
            f"{path.name:30} "
            f"{rows:>12,} rows"
        )


# -----------------------------------------------------
# 6. RECONCILE CSV COUNTS WITH MANIFEST
# -----------------------------------------------------

expected_totals = {
    "claims": manifest["rows"],
    "reimbursements": manifest["counts"]["reimbursements"],
    "employees": manifest["employees"],
    "vendors": manifest["vendors"]
}

for table, expected in expected_totals.items():

    actual = table_totals[table]

    if actual != expected:

        raise ValueError(
            f"{table}: expected {expected:,}, "
            f"found {actual:,}"
        )

    print(f"PASS: {table} = {actual:,}")


# -----------------------------------------------------
# 7. SAVE SOURCE INVENTORY
# -----------------------------------------------------

inventory_path = METADATA_DIR / "source_inventory.csv"

fieldnames = [
    "load_order",
    "target_table",
    "file_name",
    "expected_rows",
    "size_bytes",
    "row_terminator",
    "headers"
]

with inventory_path.open(
    "w",
    encoding="utf-8",
    newline=""
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()

    for item in inventory:

        record = item.copy()

        record["headers"] = json.dumps(
            item["headers"],
            ensure_ascii=False
        )

        writer.writerow(record)


# -----------------------------------------------------
# 8. GENERATE LOAD EXECUTION SQL
# -----------------------------------------------------

def sql_string(value):
    """Convert a value to an escaped SQL string."""

    return "N'" + str(value).replace("'", "''") + "'"


inventory_json = json.dumps(
    inventory,
    ensure_ascii=False,
    separators=(",", ":")
)

load_sql = f"""/*
Automated Bronze ingestion execution script.
Generated from the validated V2 source inventory.
*/

USE ExpenseAnalyticsDB;
GO

DECLARE @FilesJson NVARCHAR(MAX) =
    {sql_string(inventory_json)};

EXEC bronze.usp_load_bronze
    @SourceRoot = {sql_string(DATA_DIR)},
    @FilesJson = @FilesJson,
    @ReplaceExisting = 0;
GO
"""

load_file = BRONZE_DIR / "07_load_bronze.sql"

load_file.write_text(
    load_sql,
    encoding="utf-8-sig"
)


# -----------------------------------------------------
# 9. GENERATE RECONCILIATION SQL
# -----------------------------------------------------

queries = []

for table, expected in table_totals.items():

    queries.append(
        f"SELECT N'{table}', {expected}, "
        f"COUNT_BIG(*) FROM bronze.[{table}]"
    )

query_sql = "\nUNION ALL\n".join(queries)

validation_sql = f"""
USE ExpenseAnalyticsDB;
GO

DECLARE @Reconciliation TABLE (
    TableName NVARCHAR(128),
    SourceRows BIGINT,
    TargetRows BIGINT
);

INSERT INTO @Reconciliation (
    TableName, SourceRows, TargetRows
)
{query_sql};

SELECT
    TableName,
    SourceRows,
    TargetRows,
    TargetRows - SourceRows AS Difference,
    CASE
        WHEN SourceRows = TargetRows THEN 'PASS'
        ELSE 'FAIL'
    END AS ValidationResult
FROM @Reconciliation
ORDER BY TableName;

IF EXISTS (
    SELECT 1
    FROM @Reconciliation
    WHERE SourceRows <> TargetRows
)
    THROW 51001, 'Bronze row reconciliation failed.', 1;
GO
"""

validation_file = (
    VALIDATION_DIR / "02_validate_bronze_load.sql"
)

validation_file.write_text(
    validation_sql,
    encoding="utf-8-sig"
)


# -----------------------------------------------------
# 10. DISPLAY FINAL SOURCE SUMMARY
# -----------------------------------------------------

print("\nSOURCE INVENTORY SUMMARY")

for table, rows in table_totals.items():

    print(f"{table:20} {rows:>12,}")

print("\nTotal source files:", len(inventory))

print(
    "Total source records:",
    f"{sum(table_totals.values()):,}"
)

print("\nSOURCE VALIDATION PASSED")

print("Inventory:", inventory_path)

print("Load script:", load_file)

print("Validation script:", validation_file)
