
# Database Architecture

## 1. Project Overview

The Expense & Reimbursement Analytics System is an
end-to-end financial analytics project designed to
analyse employee expenses, reimbursements, departmental
budgets, policy violations and suspicious expense patterns.

The system uses Python, SQL Server, Excel, Power BI
and DAX to build a scalable analytics solution.

## 2. Database Environment

- Database Engine: Microsoft SQL Server Express
- Database Name: ExpenseAnalyticsDB
- Management Tool: SQL Server Management Studio (SSMS)
- Architecture: Medallion Architecture
- Data Source: Synthetic Expense Dataset V2
- Benchmark Dataset: 1,000,000 expense claims
- Employees: 30,000
- Vendors: 2,000
- Currency: INR
- Data Period: January 2023 to December 2025

## 3. Medallion Architecture

The database follows a three-layer Medallion Architecture
with an additional audit schema for ETL monitoring.

### Bronze Layer — Raw Data

Purpose:

- Ingest raw CSV records.
- Preserve source field values.
- Minimise transformations during ingestion.
- Provide a staging area for downstream processing.

All source columns are initially stored as NVARCHAR(MAX).

### Silver Layer — Cleaned and Validated Data

Planned responsibilities:

- Convert columns into appropriate SQL data types.
- Handle missing values.
- Identify duplicate records.
- Validate business rules.
- Validate relationships between tables.
- Standardise dates and financial amounts.
- Identify data quality issues.

### Gold Layer — Business-Ready Data

Planned responsibilities:

- Create fact and dimension tables.
- Implement a star schema.
- Calculate business metrics.
- Support analytical SQL queries.
- Provide reporting-ready data for Excel and Power BI.

### Audit Layer — ETL Monitoring

Purpose:

- Track ETL execution.
- Record source filenames.
- Monitor imported row counts.
- Record execution start and end times.
- Track successful and failed operations.
- Capture error messages.

## 4. Database Schemas

| Schema | Purpose |
|--------|---------|
| bronze | Raw source data |
| silver | Cleaned and validated data |
| gold | Business-ready analytical data |
| audit | ETL execution monitoring |

## 5. Bronze Layer Tables

| Table | Purpose |
|-------|---------|
| bronze.employees | Employee master data |
| bronze.departments | Department information |
| bronze.categories | Expense categories |
| bronze.vendors | Vendor master data |
| bronze.dates | Calendar information |
| bronze.budgets | Departmental budget information |
| bronze.claims | Employee expense transactions |
| bronze.reimbursements | Reimbursement transactions |
| bronze.anomaly_labels | Synthetic anomaly reference labels |

The anomaly labels are intended for evaluation and
validation, not as inputs to anomaly detection rules.

## 6. ETL Audit Table

Table: audit.etl_load_log

| Column | Description |
|--------|-------------|
| load_id | Unique execution identifier |
| layer_name | Target database layer |
| table_name | Target database table |
| source_file | Source filename |
| start_time | Execution starting time |
| end_time | Execution completion time |
| rows_loaded | Number of imported records |
| load_status | Execution status |
| error_message | Error details |

Supported execution statuses:

- STARTED
- SUCCESS
- FAILED

## 7. Data Pipeline

```mermaid
flowchart TD
    A[Python Synthetic Data Generator] --> B[CSV Files]
    B --> C[Bronze Layer]
    C --> D[Silver Layer]
    D --> E[Gold Layer]
    E --> F[Power BI]
    E --> G[Excel]
    C -. Execution Logs .-> H[Audit Layer]
    D -. Execution Logs .-> H
    E -. Execution Logs .-> H
```

## 8. Database Implementation

The following database setup scripts are maintained
under the SQL directory:

| Script | Purpose |
|--------|---------|
| 01_create_database.sql | Create the database |
| 02_create_schemas.sql | Create database schemas |
| 03_create_bronze_tables.sql | Create raw staging tables |
| 04_create_audit_tables.sql | Create ETL audit table |
| 05_test_bulk_insert.sql | Test CSV ingestion |
| 01_validate_database_structure.sql | Inspect database structure |

## 9. Validation Results

| Validation Check | Result |
|------------------|--------|
| Database creation | Passed |
| Database schema creation | Passed |
| Bronze table creation | Passed |
| Expected Bronze table count | 9 |
| Audit table creation | Passed |
| Expected audit table count | 1 |
| CSV bulk ingestion test | Passed |
| Transaction rollback test | Passed |
| Department rows after rollback | 0 |

## 10. Design Decisions

### Metadata-Driven Table Creation

Python automatically generates Bronze table definitions
from source CSV headers, reducing manual SQL development
and column naming errors.

### Raw Data Preservation

The Bronze layer uses text-based staging columns to
preserve source field values before type conversion.

### Batch Processing

Large datasets are generated in batches to reduce
memory consumption and improve scalability.

### Transaction Management

The initial bulk ingestion test uses a transaction
and rollback to avoid permanently inserting test records.

### ETL Monitoring

A dedicated audit table provides the foundation for
monitoring future automated ingestion processes.

### Synthetic Data Transparency

The dataset is artificially generated for portfolio
development. It does not contain actual company
financial records or real employee information.

## 11. Current Implementation Status

- Database environment: Completed
- Bronze schema: Completed
- Bronze table structure: Completed
- Audit table structure: Completed
- Initial bulk ingestion test: Completed
- Permanent Bronze ingestion: Pending
- Automated ETL logging: Pending
- Silver transformations: Pending
- Gold dimensional modelling: Pending
- Power BI reporting: Pending
- Excel reporting: Pending

## 12. Future Enhancements

- Automated CSV ingestion using stored procedures.
- Batch-level ETL monitoring.
- Source-to-target row count reconciliation.
- Data quality validation framework.
- SQL indexes and query optimisation.
- Dimensional modelling using a star schema.
- Advanced SQL business analysis.
- Power BI dashboards and DAX measures.
- Excel-based financial reporting.
- Scalability testing towards 10 million expense claims,
  subject to database storage and hardware limitations.
