
# Bronze Layer Data Ingestion Report

## 1. Project Overview

The Expense & Reimbursement Analytics System uses
a metadata-driven ingestion pipeline to process large-scale
synthetic employee expense and reimbursement data.

The Bronze layer preserves raw source records before
data cleaning, transformation and analytical modelling.

## 2. Technical Environment

- Database: ExpenseAnalyticsDB
- Database engine: Microsoft SQL Server Express
- Management tool: SQL Server Management Studio
- Architecture: Medallion Architecture
- Programming language: Python
- Source dataset: Synthetic Expense Generator V2.0
- Source directory: data/benchmark_1m
- Reporting currency: INR
- Source data period: 2023–2025

## 3. Source-to-Target Reconciliation

| Table | Source Rows | Target Rows | Difference | Status |
|---|---:|---:|---:|---|
| Claims | 1000000 | 1000000 | 0 | PASS |
| Reimbursements | 934098 | 934098 | 0 | PASS |
| Employees | 30000 | 30000 | 0 | PASS |
| Vendors | 2000 | 2000 | 0 | PASS |
| Departments | 10 | 10 | 0 | PASS |
| Categories | 9 | 9 | 0 | PASS |
| Dates | 1186 | 1186 | 0 | PASS |
| Budgets | 360 | 360 | 0 | PASS |
| Anomaly Labels | 5000 | 5000 | 0 | PASS |
| Total | 1972663 | 1972663 | 0 | PASS |

All nine source-to-target row count reconciliation
checks passed successfully.

## 4. ETL Pipeline Implementation

The ingestion pipeline consists of the following stages:

1. Read source CSV files.
2. Validate source headers and record counts.
3. Generate a metadata-driven source inventory.
4. Generate SQL execution scripts.
5. Execute automated BULK INSERT commands.
6. Validate imported record counts.
7. Record execution results in the audit table.
8. Commit the transaction.
9. Perform post-ingestion integrity validation.

## 5. Stored Procedure

Procedure: bronze.usp_load_bronze

The stored procedure implements:

- Dynamic SQL
- Metadata-driven ingestion
- Automated file processing
- Transaction management
- Duplicate-load prevention
- Error handling using TRY and CATCH
- Source-to-target reconciliation
- Run-level and file-level audit logging
- Application locking

## 6. Actual Performance Results

| Metric | Result |
|---|---|
| Successful ETL run ID | 1 |
| Total expense claims | 1,000,000 |
| Total imported records | 1,972,663 |
| Source dataset size | 168.27 MB |
| Python generation time | 67.46 seconds |
| SQL ingestion time | 632.911 seconds |
| SQL ingestion duration | 10 minutes 32.911 seconds |
| SQL ingestion throughput | Approximately 3,117 rows/second |
| Populated Bronze tables | 9 |
| Row count difference | 0 |
| Reconciliation checks passed | 9 out of 9 |

Database allocated size: [Enter actual result]

Transaction log allocated size: [Enter actual result]

## 7. Data Quality Validation

The following identifier and relationship checks were
implemented:

- Missing claim IDs
- Duplicate claim IDs
- Missing employee master IDs
- Duplicate employee master IDs
- Missing employee references
- Invalid employee references
- Invalid category references
- Invalid vendor references
- Invalid department references
- Invalid reimbursement references

Validation results: [Confirm all ten error counts are zero]

## 8. Duplicate-Load Protection

An additional ingestion attempt was automatically
prevented because the Bronze tables already contained data.

| Run ID | Records Loaded | Status |
|---|---:|---|
| 1 | 1,972,663 | SUCCESS |
| 38 | 0 | FAILED |

Run 38 was rejected by the duplicate-load safeguard.
No additional source records were inserted.

## 9. Design Decisions

### Metadata-Driven Ingestion

Source metadata automatically determines the files
and tables involved in ingestion.

### Transaction Management

The complete load is executed inside a transaction.
Catchable execution errors trigger a rollback to
prevent partially committed ingestion.

### Audit Logging

The audit.etl_load_log table tracks execution status,
file-level row counts, timestamps and error messages.

### Raw Data Preservation

The Bronze tables retain source fields as text.
Data type conversion and business-rule validation
will be implemented in the Silver layer.

## 10. Limitations

The dataset is synthetic and does not represent
actual company financial transactions.

Row count reconciliation does not independently
establish equality of every source and target value.

The Bronze tables are not yet optimised for
analytical queries.

## 11. Conclusion

The automated ingestion pipeline successfully loaded
1,972,663 records across nine Bronze tables.

All nine source-to-target reconciliation checks
returned matching counts. Duplicate-load protection
was also demonstrated successfully.

The Bronze layer provides the foundation for
Silver layer transformation, Gold dimensional modelling
and downstream Power BI and Excel reporting.
