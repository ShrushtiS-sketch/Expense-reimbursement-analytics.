-- Bronze Layer Table Creation
-- Generated from actual V2 CSV headers

USE ExpenseAnalyticsDB;
GO


-- Source file: employees.csv

IF OBJECT_ID(N'bronze.employees', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[employees] (
        [employee_id] NVARCHAR(MAX) NULL,
        [employee_name] NVARCHAR(MAX) NULL,
        [department_id] NVARCHAR(MAX) NULL,
        [location] NVARCHAR(MAX) NULL,
        [grade] NVARCHAR(MAX) NULL,
        [manager_id] NVARCHAR(MAX) NULL,
        [hire_date] NVARCHAR(MAX) NULL,
        [country] NVARCHAR(MAX) NULL,
        [is_manager] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: departments.csv

IF OBJECT_ID(N'bronze.departments', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[departments] (
        [department_id] NVARCHAR(MAX) NULL,
        [department_name] NVARCHAR(MAX) NULL,
        [business_unit] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: categories.csv

IF OBJECT_ID(N'bronze.categories', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[categories] (
        [category_id] NVARCHAR(MAX) NULL,
        [category_name] NVARCHAR(MAX) NULL,
        [policy_limit] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: vendors.csv

IF OBJECT_ID(N'bronze.vendors', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[vendors] (
        [vendor_id] NVARCHAR(MAX) NULL,
        [vendor_name] NVARCHAR(MAX) NULL,
        [category_id] NVARCHAR(MAX) NULL,
        [city] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: dates.csv

IF OBJECT_ID(N'bronze.dates', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[dates] (
        [date] NVARCHAR(MAX) NULL,
        [year] NVARCHAR(MAX) NULL,
        [quarter] NVARCHAR(MAX) NULL,
        [month] NVARCHAR(MAX) NULL,
        [month_name] NVARCHAR(MAX) NULL,
        [day_name] NVARCHAR(MAX) NULL,
        [is_weekend] NVARCHAR(MAX) NULL,
        [is_holiday] NVARCHAR(MAX) NULL,
        [is_holiday_india] NVARCHAR(MAX) NULL,
        [is_holiday_singapore] NVARCHAR(MAX) NULL,
        [is_holiday_united_kingdom] NVARCHAR(MAX) NULL,
        [is_holiday_united_arab_emirates] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: budgets.csv

IF OBJECT_ID(N'bronze.budgets', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[budgets] (
        [department_id] NVARCHAR(MAX) NULL,
        [year] NVARCHAR(MAX) NULL,
        [month] NVARCHAR(MAX) NULL,
        [budget_amount] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: claims_001.csv

IF OBJECT_ID(N'bronze.claims', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[claims] (
        [claim_id] NVARCHAR(MAX) NULL,
        [employee_id] NVARCHAR(MAX) NULL,
        [category_id] NVARCHAR(MAX) NULL,
        [vendor_id] NVARCHAR(MAX) NULL,
        [expense_date] NVARCHAR(MAX) NULL,
        [submission_date] NVARCHAR(MAX) NULL,
        [amount] NVARCHAR(MAX) NULL,
        [payment_method] NVARCHAR(MAX) NULL,
        [receipt_no] NVARCHAR(MAX) NULL,
        [original_currency] NVARCHAR(MAX) NULL,
        [exchange_rate] NVARCHAR(MAX) NULL,
        [original_amount] NVARCHAR(MAX) NULL,
        [over_limit] NVARCHAR(MAX) NULL,
        [late_submission] NVARCHAR(MAX) NULL,
        [missing_required_receipt] NVARCHAR(MAX) NULL,
        [policy_violation] NVARCHAR(MAX) NULL,
        [status] NVARCHAR(MAX) NULL,
        [decision_date] NVARCHAR(MAX) NULL,
        [rejection_reason] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: reimbursements_001.csv

IF OBJECT_ID(N'bronze.reimbursements', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[reimbursements] (
        [reimbursement_id] NVARCHAR(MAX) NULL,
        [claim_id] NVARCHAR(MAX) NULL,
        [approval_date] NVARCHAR(MAX) NULL,
        [payment_date] NVARCHAR(MAX) NULL,
        [paid_amount] NVARCHAR(MAX) NULL,
        [reimbursement_status] NVARCHAR(MAX) NULL,
        [approved_amount] NVARCHAR(MAX) NULL
    );

END;
GO


-- Source file: anomaly_labels_001.csv

IF OBJECT_ID(N'bronze.anomaly_labels', N'U') IS NULL
BEGIN

    CREATE TABLE bronze.[anomaly_labels] (
        [source_claim_id] NVARCHAR(MAX) NULL,
        [claim_id] NVARCHAR(MAX) NULL,
        [pattern] NVARCHAR(MAX) NULL
    );

END;
GO
