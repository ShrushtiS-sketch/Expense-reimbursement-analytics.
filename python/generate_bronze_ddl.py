
# =====================================================
# PROJECT: Expense & Reimbursement Analytics System
# PURPOSE: Generate Bronze table DDL from CSV headers
# =====================================================

from pathlib import Path
import csv

# -----------------------------------------------------
# 1. CONFIGURE PROJECT PATHS
# -----------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "benchmark_1m"

SQL_DIR = ROOT / "sql" / "bronze"

SQL_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# -----------------------------------------------------
# 2. MAP CSV FILES TO DATABASE TABLES
# -----------------------------------------------------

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

# -----------------------------------------------------
# 3. PROTECT SQL COLUMN AND TABLE NAMES
# -----------------------------------------------------

def quote_identifier(name):

    return "[" + name.replace("]", "]]") + "]"


# -----------------------------------------------------
# 4. INITIALISE SQL STATEMENTS
# -----------------------------------------------------

statements = [
    "-- Bronze Layer Table Creation",
    "-- Generated from actual V2 CSV headers",
    "",
    "USE ExpenseAnalyticsDB;",
    "GO",
    ""
]

# -----------------------------------------------------
# 5. READ CSV HEADERS AND GENERATE SQL
# -----------------------------------------------------

for table, filename in source_files.items():

    path = DATA_DIR / filename

    with open(
        path,
        encoding="utf-8-sig",
        newline=""
    ) as file:

        columns = next(csv.reader(file))

    # Check for empty column names

    if any(not col.strip() for col in columns):

        raise ValueError(
            f"Empty column name in {filename}"
        )

    # Check for duplicate column names

    if len(columns) != len(
        set(col.casefold() for col in columns)
    ):

        raise ValueError(
            f"Duplicate columns in {filename}"
        )

    # Generate SQL column definitions

    definitions = []

    for column in columns:

        definitions.append(
            f"        {quote_identifier(column)} "
            "NVARCHAR(MAX) NULL"
        )

    column_sql = ",\n".join(definitions)

    # Generate CREATE TABLE statement

    statement = f"""
-- Source file: {filename}

IF OBJECT_ID(N'bronze.{table}', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.{quote_identifier(table)} (
{column_sql}
    );

END;
GO
"""

    statements.append(statement)

    print(
        f"Generated bronze.{table}: "
        f"{len(columns)} columns"
    )

# -----------------------------------------------------
# 6. SAVE GENERATED SQL FILE
# -----------------------------------------------------

output_file = (
    SQL_DIR / "03_create_bronze_tables.sql"
)

output_file.write_text(
    "\n".join(statements),
    encoding="utf-8"
)

# -----------------------------------------------------
# 7. DISPLAY SUCCESS MESSAGE
# -----------------------------------------------------

print("\nBRONZE DDL GENERATED SUCCESSFULLY")

print(output_file)
