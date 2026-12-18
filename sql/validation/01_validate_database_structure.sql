
/*
========================================================
Project: Expense & Reimbursement Analytics System
Script: Database Structure Validation
Purpose: Verify database schemas and Bronze tables
========================================================
*/

USE ExpenseAnalyticsDB;
GO

-- 1. Verify current database

SELECT
    DB_NAME() AS DatabaseName;
GO

-- 2. Verify database schemas

SELECT
    schema_id,
    name AS SchemaName
FROM sys.schemas
WHERE name IN (
    'bronze',
    'silver',
    'gold',
    'audit'
)
ORDER BY name;
GO

-- 3. List all Bronze tables

SELECT
    s.name AS SchemaName,
    t.name AS TableName
FROM sys.tables t
INNER JOIN sys.schemas s
    ON t.schema_id = s.schema_id
WHERE s.name = 'bronze'
ORDER BY t.name;
GO

-- 4. Count Bronze tables

SELECT
    COUNT(*) AS BronzeTableCount
FROM sys.tables t
INNER JOIN sys.schemas s
    ON t.schema_id = s.schema_id
WHERE s.name = 'bronze';
GO

-- 5. Inspect all Bronze columns

SELECT
    TABLE_SCHEMA,
    TABLE_NAME,
    ORDINAL_POSITION,
    COLUMN_NAME,
    DATA_TYPE,
    CHARACTER_MAXIMUM_LENGTH,
    IS_NULLABLE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_SCHEMA = 'bronze'
ORDER BY
    TABLE_NAME,
    ORDINAL_POSITION;
GO

-- 6. Verify the claims table

SELECT TOP 10 *
FROM bronze.claims;
GO

-- 7. Check current claim row count

SELECT
    COUNT_BIG(*) AS TotalClaims
FROM bronze.claims;
GO
