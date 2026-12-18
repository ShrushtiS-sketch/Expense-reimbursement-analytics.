/*
========================================================
Project: Expense & Reimbursement Analytics System
Script: Schema Creation
Purpose: Implement Medallion Architecture
========================================================
*/

USE ExpenseAnalyticsDB;
GO

-- Create Bronze schema

IF SCHEMA_ID(N'bronze') IS NULL
BEGIN

    EXEC(N'CREATE SCHEMA bronze AUTHORIZATION dbo');

END;
GO

-- Create Silver schema

IF SCHEMA_ID(N'silver') IS NULL
BEGIN

    EXEC(N'CREATE SCHEMA silver AUTHORIZATION dbo');

END;
GO

-- Create Gold schema

IF SCHEMA_ID(N'gold') IS NULL
BEGIN

    EXEC(N'CREATE SCHEMA gold AUTHORIZATION dbo');

END;
GO

-- Create Audit schema

IF SCHEMA_ID(N'audit') IS NULL
BEGIN

    EXEC(N'CREATE SCHEMA audit AUTHORIZATION dbo');

END;
GO

-- Verify schemas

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