
/*
========================================================
Project: Expense & Reimbursement Analytics System
Script: ETL Audit Table Creation
Purpose: Track ETL execution and data loading activities
========================================================
*/

USE ExpenseAnalyticsDB;
GO

-- Create audit table if it does not already exist

IF OBJECT_ID(N'audit.etl_load_log', N'U') IS NULL
BEGIN

    CREATE TABLE audit.etl_load_log (

        load_id BIGINT IDENTITY(1,1)
            PRIMARY KEY,

        layer_name VARCHAR(20)
            NOT NULL,

        table_name NVARCHAR(128)
            NOT NULL,

        source_file NVARCHAR(500),

        start_time DATETIME2(3)
            NOT NULL
            DEFAULT SYSDATETIME(),

        end_time DATETIME2(3),

        rows_loaded BIGINT,

        load_status VARCHAR(20)
            NOT NULL
            DEFAULT 'STARTED',

        error_message NVARCHAR(MAX),

        CONSTRAINT CK_etl_load_status
            CHECK (
                load_status IN (
                    'STARTED',
                    'SUCCESS',
                    'FAILED'
                )
            )

    );

    PRINT 'ETL audit table created successfully';

END
ELSE
BEGIN

    PRINT 'ETL audit table already exists';

END;
GO

-- Verify audit table

SELECT TOP 10 *
FROM audit.etl_load_log;
GO
