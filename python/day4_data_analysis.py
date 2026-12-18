# =====================================================
# PROJECT: Expense & Reimbursement Analytics System
# DAY 4: Exploratory Data Analysis
# =====================================================

from pathlib import Path
import json

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Project directories
ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "data" / "day4_trial"

OUTPUT_DIR = ROOT / "docs" / "day4"

CHART_DIR = OUTPUT_DIR / "charts"

# Create output folders automatically
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CHART_DIR.mkdir(parents=True, exist_ok=True)

# Chart style
sns.set_theme(style="whitegrid")

print("Project location:", ROOT)
print("Dataset location:", DATA_DIR)

# =====================================================
# LOAD DATASETS
# =====================================================

claims = pd.read_csv(
    DATA_DIR / "claims_001.csv"
)

employees = pd.read_csv(
    DATA_DIR / "employees.csv"
)

departments = pd.read_csv(
    DATA_DIR / "departments.csv"
)

categories = pd.read_csv(
    DATA_DIR / "categories.csv"
)

vendors = pd.read_csv(
    DATA_DIR / "vendors.csv"
)

dates = pd.read_csv(
    DATA_DIR / "dates.csv"
)

budgets = pd.read_csv(
    DATA_DIR / "budgets.csv"
)

reimbursements = pd.read_csv(
    DATA_DIR / "reimbursements_001.csv"
)

anomaly_labels = pd.read_csv(
    DATA_DIR / "anomaly_labels_001.csv"
)

tables = {
    "Claims": claims,
    "Employees": employees,
    "Departments": departments,
    "Categories": categories,
    "Vendors": vendors,
    "Dates": dates,
    "Budgets": budgets,
    "Reimbursements": reimbursements,
    "Anomaly Labels": anomaly_labels
}

print("\nDATASETS LOADED SUCCESSFULLY")

for name, df in tables.items():
    print(
        f"{name}: {len(df):,} rows, "
        f"{len(df.columns)} columns"
    )

    # =====================================================
# DATA QUALITY VALIDATION
# =====================================================

checks = []


def add_check(name, actual, expected):

    checks.append({
        "check": name,
        "actual": actual,
        "expected": expected,
        "result": (
            "PASS" if actual == expected else "FAIL"
        )
    })


# Validate row counts
add_check("Claims row count", len(claims), 100000)

add_check("Employees row count", len(employees), 30000)


# Validate primary keys
primary_keys = {
    "Claims": "claim_id",
    "Employees": "employee_id",
    "Departments": "department_id",
    "Categories": "category_id",
    "Vendors": "vendor_id"
}

for name, key in primary_keys.items():

    df = tables[name]

    if key not in df.columns:
        raise KeyError(f"{key} not found in {name}")

    add_check(
        f"{name}: Duplicate primary keys",
        int(df[key].duplicated().sum()),
        0
    )

    add_check(
        f"{name}: Missing primary keys",
        int(df[key].isna().sum()),
        0
    )


# Validate foreign keys
relationships = [
    (claims, employees, "employee_id", False),
    (claims, categories, "category_id", False),
    (claims, vendors, "vendor_id", True),
    (employees, departments, "department_id", False),
    (reimbursements, claims, "claim_id", False)
]

for child, parent, key, nullable in relationships:

    invalid = (
        child[key].notna()
        & ~child[key].isin(parent[key])
    ).sum()

    add_check(
        f"Invalid references: {key}",
        int(invalid),
        0
    )

    if not nullable:

        add_check(
            f"Missing foreign key: {key}",
            int(child[key].isna().sum()),
            0
        )


# Save validation results
validation = pd.DataFrame(checks)

print("\nDATA QUALITY REPORT")
print(validation.to_string(index=False))

validation.to_csv(
    OUTPUT_DIR / "validation_results.csv",
    index=False
)

if (validation["result"] == "FAIL").any():
    raise ValueError(
        "Data quality validation failed. "
        "Review validation_results.csv."
    )

print("\nINITIAL DATA QUALITY CHECKS PASSED")

# =====================================================
# DATA PREPARATION
# =====================================================

def find_column(df, candidates):

    for column in candidates:

        if column in df.columns:
            return column

    raise KeyError(
        f"Expected one of {candidates}. "
        f"Available columns: {df.columns.tolist()}"
    )


# Identify date column
expense_date_col = find_column(
    claims,
    ["expense_date", "transaction_date", "claim_date"]
)

# Identify reporting amount
amount_col = find_column(
    claims,
    [
        "amount_inr",
        "claimed_amount_inr",
        "amount_base",
        "base_amount",
        "amount",
        "claim_amount",
        "claimed_amount"
    ]
)

# Identify currency if available
currency_col = next(
    (
        col for col in ["currency", "currency_code"]
        if col in claims.columns
    ),
    None
)

# Prevent aggregation of mixed currencies
if currency_col and amount_col in [
    "amount", "claim_amount", "claimed_amount"
]:

    if claims[currency_col].nunique() > 1:

        raise ValueError(
            "Multiple currencies detected. "
            "Use a verified reporting currency amount."
        )


# Convert data types
claims[expense_date_col] = pd.to_datetime(
    claims[expense_date_col],
    errors="coerce"
)

claims[amount_col] = pd.to_numeric(
    claims[amount_col],
    errors="coerce"
)

# Validate converted values
invalid_dates = claims[expense_date_col].isna().sum()

invalid_amounts = (
    claims[amount_col].isna()
    | (claims[amount_col] <= 0)
).sum()

print("\nInvalid expense dates:", invalid_dates)
print("Invalid expense amounts:", invalid_amounts)

if invalid_dates > 0 or invalid_amounts > 0:
    raise ValueError(
        "Invalid expense dates or amounts detected."
    )

# Create time-based columns
claims["year"] = claims[expense_date_col].dt.year

claims["month"] = claims[expense_date_col].dt.month

claims["month_name"] = (
    claims[expense_date_col].dt.month_name()
)

claims["year_month"] = (
    claims[expense_date_col]
    .dt.to_period("M")
    .astype(str)
)

print("\nAnalysis date column:", expense_date_col)
print("Analysis amount column:", amount_col)

print(
    "First expense date:",
    claims[expense_date_col].min()
)

print(
    "Last expense date:",
    claims[expense_date_col].max()
)

# =====================================================
# MERGE RELATED TABLES
# =====================================================

department_col = find_column(
    departments,
    ["department_name", "department", "name"]
)

category_col = find_column(
    categories,
    ["category_name", "category", "name"]
)

employee_lookup = employees[
    ["employee_id", "department_id"]
]

department_lookup = departments[
    ["department_id", department_col]
].rename(
    columns={department_col: "department_name"}
)

category_lookup = categories[
    ["category_id", category_col]
].rename(
    columns={category_col: "category_name"}
)

# Join claims with employees
analysis = claims.merge(
    employee_lookup,
    on="employee_id",
    how="left",
    validate="many_to_one"
)

# Join departments
analysis = analysis.merge(
    department_lookup,
    on="department_id",
    how="left",
    validate="many_to_one"
)

# Join categories
analysis = analysis.merge(
    category_lookup,
    on="category_id",
    how="left",
    validate="many_to_one"
)

# Ensure joins did not increase row count
assert len(analysis) == len(claims)

print("\nDATA MERGING COMPLETED")
print("Rows after merging:", len(analysis))

print(analysis.head())

# =====================================================
# BUSINESS KPI CALCULATIONS
# =====================================================

total_claims = len(claims)

total_expense = claims[amount_col].sum()

average_claim = claims[amount_col].mean()

median_claim = claims[amount_col].median()

highest_claim = claims[amount_col].max()

active_employees = claims["employee_id"].nunique()

missing_vendors = claims["vendor_id"].isna().sum()

kpis = {
    "total_claims": int(total_claims),
    "total_claimed_expense": float(total_expense),
    "average_claim_amount": float(average_claim),
    "median_claim_amount": float(median_claim),
    "highest_claim_amount": float(highest_claim),
    "employees_with_claims": int(active_employees),
    "missing_vendor_count": int(missing_vendors),
    "amount_column": amount_col
}

print("\nBUSINESS KPIs")

for name, value in kpis.items():
    print(f"{name}: {value}")


# =====================================================
# CHART 1: MONTHLY EXPENSE TREND
# =====================================================

monthly = (
    analysis.groupby("year_month")[amount_col]
    .sum()
    .reset_index(name="total_expense")
    .sort_values("year_month")
)

monthly.to_csv(
    OUTPUT_DIR / "monthly_spend.csv",
    index=False
)

plt.figure(figsize=(14, 6))

sns.lineplot(
    data=monthly,
    x="year_month",
    y="total_expense",
    marker="o"
)

plt.title("Monthly Employee Expense Trend")
plt.xlabel("Year and Month")
plt.ylabel("Total Claimed Expense")
plt.xticks(rotation=90)

plt.tight_layout()

plt.savefig(
    CHART_DIR / "01_monthly_spend.png",
    dpi=150
)

plt.close()

print("Monthly expense chart saved")

# =====================================================
# CHART 2: ANNUAL EXPENSE GROWTH
# =====================================================

annual = (
    analysis.groupby("year")[amount_col]
    .sum()
    .reset_index(name="total_expense")
    .sort_values("year")
)

annual["yoy_growth_pct"] = (
    annual["total_expense"].pct_change() * 100
)

annual.to_csv(
    OUTPUT_DIR / "annual_growth.csv",
    index=False
)

print("\nANNUAL EXPENSE SUMMARY")
print(annual)

plt.figure(figsize=(10, 5))

sns.barplot(
    data=annual,
    x="year",
    y="total_expense"
)

plt.title("Annual Employee Expenses")
plt.xlabel("Year")
plt.ylabel("Total Claimed Expense")

plt.tight_layout()

plt.savefig(
    CHART_DIR / "02_annual_growth.png",
    dpi=150
)

plt.close()

# =====================================================
# CHART 3: MONTHLY SEASONALITY
# =====================================================

# First calculate spending for each year and month
monthly_totals = (
    analysis.groupby(["year", "month"])[amount_col]
    .sum()
    .reset_index(name="monthly_expense")
)

# Average the monthly totals across observed years
seasonality = (
    monthly_totals.groupby("month")["monthly_expense"]
    .mean()
    .reset_index(name="average_monthly_expense")
)

seasonality.to_csv(
    OUTPUT_DIR / "seasonality_summary.csv",
    index=False
)

plt.figure(figsize=(12, 5))

sns.barplot(
    data=seasonality,
    x="month",
    y="average_monthly_expense"
)

plt.title("Average Spending by Calendar Month")
plt.xlabel("Month Number")
plt.ylabel("Average Monthly Expense")

plt.tight_layout()

plt.savefig(
    CHART_DIR / "03_seasonality.png",
    dpi=150
)

plt.close()

# =====================================================
# CHART 4: DEPARTMENT EXPENSES
# =====================================================

department_summary = (
    analysis.groupby("department_name")
    .agg(
        total_expense=(amount_col, "sum"),
        claim_count=("claim_id", "count"),
        average_claim=(amount_col, "mean"),
        active_employees=("employee_id", "nunique")
    )
    .reset_index()
    .sort_values("total_expense", ascending=False)
)

department_summary["spend_per_active_employee"] = (
    department_summary["total_expense"]
    / department_summary["active_employees"]
)

department_summary.to_csv(
    OUTPUT_DIR / "department_summary.csv",
    index=False
)

plt.figure(figsize=(10, 6))

sns.barplot(
    data=department_summary,
    x="total_expense",
    y="department_name"
)

plt.title("Department-wise Expense Analysis")
plt.xlabel("Total Claimed Expense")
plt.ylabel("Department")

plt.tight_layout()

plt.savefig(
    CHART_DIR / "04_department_spend.png",
    dpi=150
)

plt.close()

# =====================================================
# CHART 5: CATEGORY EXPENSES
# =====================================================

category_summary = (
    analysis.groupby("category_name")
    .agg(
        total_expense=(amount_col, "sum"),
        claim_count=("claim_id", "count")
    )
    .reset_index()
    .sort_values("total_expense", ascending=False)
)

category_summary["expense_share_pct"] = (
    category_summary["total_expense"]
    / total_expense * 100
)

category_summary.to_csv(
    OUTPUT_DIR / "category_summary.csv",
    index=False
)

plt.figure(figsize=(10, 6))

sns.barplot(
    data=category_summary,
    x="total_expense",
    y="category_name"
)

plt.title("Expense Category Breakdown")
plt.xlabel("Total Claimed Expense")
plt.ylabel("Expense Category")

plt.tight_layout()

plt.savefig(
    CHART_DIR / "05_category_spend.png",
    dpi=150
)

plt.close()

# =====================================================
# CHART 6: APPROVAL STATUS
# =====================================================

status_col = find_column(
    claims,
    ["approval_status", "claim_status", "status"]
)

status = (
    claims[status_col]
    .astype("string")
    .str.strip()
    .str.lower()
    .fillna("unknown")
)

approval_summary = (
    status.value_counts()
    .rename_axis("status")
    .reset_index(name="claim_count")
)

approval_summary["percentage"] = (
    approval_summary["claim_count"]
    / total_claims * 100
)

approval_summary.to_csv(
    OUTPUT_DIR / "approval_summary.csv",
    index=False
)

print("\nAPPROVAL STATUS SUMMARY")
print(approval_summary)

kpis["approval_rate_pct"] = float(
    (status == "approved").mean() * 100
)

kpis["rejection_rate_pct"] = float(
    (status == "rejected").mean() * 100
)

plt.figure(figsize=(8, 5))

sns.barplot(
    data=approval_summary,
    x="status",
    y="claim_count"
)

plt.title("Expense Claim Approval Status")
plt.xlabel("Claim Status")
plt.ylabel("Number of Claims")

plt.tight_layout()

plt.savefig(
    CHART_DIR / "06_approval_status.png",
    dpi=150
)

plt.close()

# =====================================================
# CHART 7: SUBMISSION DELAY
# =====================================================

submission_col = find_column(
    claims,
    ["submission_date", "submitted_date", "submit_date"]
)

claims[submission_col] = pd.to_datetime(
    claims[submission_col],
    errors="coerce"
)

claims["submission_delay"] = (
    claims[submission_col]
    - claims[expense_date_col]
).dt.days

invalid_delays = (
    claims["submission_delay"].isna()
    | (claims["submission_delay"] < 0)
).sum()

print("Invalid submission delays:", invalid_delays)

if invalid_delays > 0:
    raise ValueError(
        "Invalid submission dates detected."
    )

average_delay = claims["submission_delay"].mean()

kpis["average_submission_delay_days"] = float(
    average_delay
)

plt.figure(figsize=(10, 5))

sns.histplot(
    data=claims,
    x="submission_delay",
    bins=30
)

plt.title("Expense Submission Delay Distribution")
plt.xlabel("Submission Delay in Days")
plt.ylabel("Number of Claims")

plt.tight_layout()

plt.savefig(
    CHART_DIR / "07_submission_delay.png",
    dpi=150
)

plt.close()

# =====================================================
# CHART 8: REIMBURSEMENT TURNAROUND
# =====================================================

payment_col = find_column(
    reimbursements,
    [
        "payment_date",
        "paid_date",
        "reimbursement_date",
        "reimbursed_date"
    ]
)

payment_data = reimbursements[
    ["claim_id", payment_col]
].copy()

payment_data["payment_date"] = pd.to_datetime(
    payment_data[payment_col],
    errors="coerce"
)

# Find first recorded payment for each claim
first_payment = (
    payment_data.groupby("claim_id")["payment_date"]
    .min()
    .reset_index()
)

payment_analysis = first_payment.merge(
    claims[["claim_id", submission_col]],
    on="claim_id",
    how="inner",
    validate="one_to_one"
)

payment_analysis["turnaround_days"] = (
    payment_analysis["payment_date"]
    - payment_analysis[submission_col]
).dt.days

valid_turnaround = payment_analysis.loc[
    payment_analysis["turnaround_days"].notna()
    & (payment_analysis["turnaround_days"] >= 0),
    "turnaround_days"
]

print(
    "Claims with valid payment turnaround:",
    len(valid_turnaround)
)

if not valid_turnaround.empty:

    average_turnaround = valid_turnaround.mean()

    kpis["average_first_payment_days"] = float(
        average_turnaround
    )

    plt.figure(figsize=(10, 5))

    sns.histplot(
        valid_turnaround,
        bins=30
    )

    plt.title("Time to First Reimbursement")
    plt.xlabel("Days After Claim Submission")
    plt.ylabel("Number of Claims")

    plt.tight_layout()

    plt.savefig(
        CHART_DIR / "08_reimbursement_turnaround.png",
        dpi=150
    )

    plt.close()

else:

    print("No valid payment dates found")


# =====================================================
# SAVE FINAL BUSINESS RESULTS
# =====================================================

with open(
    OUTPUT_DIR / "kpi_summary.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(kpis, file, indent=4)


print("\n" + "=" * 60)
print("FINAL BUSINESS INSIGHTS")
print("=" * 60)

peak_month = monthly.loc[
    monthly["total_expense"].idxmax()
]

top_department = department_summary.iloc[0]

top_category = category_summary.iloc[0]

print(
    "Highest spending period:",
    peak_month["year_month"]
)

print(
    "Highest spending department:",
    top_department["department_name"]
)

print(
    "Highest spending category:",
    top_category["category_name"]
)

print("\nFINAL KPIs")

for name, value in kpis.items():
    print(f"{name}: {value}")

print("\nDAY 4 ANALYSIS COMPLETED")
print("Reports saved in:", OUTPUT_DIR)
print("Charts saved in:", CHART_DIR)
