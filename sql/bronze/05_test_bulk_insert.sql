
/*
========================================================
Project: Expense & Reimbursement Analytics System
Script: Bulk Insert Test
Purpose: Verify CSV ingestion into SQL Server
========================================================
*/

USE ExpenseAnalyticsDB;
GO

SET XACT_ABORT ON;

BEGIN TRY

    -- Start a temporary transaction

    BEGIN TRANSACTION;

    -- Import department records

    BULK INSERT bronze.departments

    FROM 'C:\ExpenseProject\data\benchmark_1m\departments.csv'

    WITH (
        FORMAT = 'CSV',
        FIRSTROW = 2,
        FIELDQUOTE = '"',
        FIELDTERMINATOR = ',',
        ROWTERMINATOR = '0x0a',
        CODEPAGE = '65001',
        TABLOCK
    );

    -- Validate imported row count

    SELECT
        COUNT_BIG(*) AS TestDepartmentRows
    FROM bronze.departments;

    -- Preview imported records

    SELECT TOP 10 *
    FROM bronze.departments;

    -- Undo the test import

    ROLLBACK TRANSACTION;

    PRINT 'Bulk ingestion test completed successfully';

END TRY

BEGIN CATCH

    -- Undo changes if an error occurs

    IF @@TRANCOUNT > 0

        ROLLBACK TRANSACTION;

    -- Display the original SQL Server error

    THROW;

END CATCH;
GO

-- Confirm that test records were removed

SELECT
    COUNT_BIG(*) AS RowsAfterRollback
FROM bronze.departments;
GO
