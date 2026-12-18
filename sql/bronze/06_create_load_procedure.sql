
/*
========================================================
Project: Expense & Reimbursement Analytics System
Purpose: Automated Bronze Layer Data Ingestion
========================================================
*/

USE ExpenseAnalyticsDB;
GO

-- Extend the existing audit table to group
-- individual file loads under a single ETL run.

IF COL_LENGTH(
    N'audit.etl_load_log',
    N'run_id'
) IS NULL
BEGIN

    ALTER TABLE audit.etl_load_log
    ADD run_id BIGINT NULL;

END;
GO


CREATE OR ALTER PROCEDURE bronze.usp_load_bronze

    @SourceRoot NVARCHAR(500),

    @FilesJson NVARCHAR(MAX),

    @ReplaceExisting BIT = 0

AS
BEGIN

    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    -- Do not execute within another transaction.

    IF @@TRANCOUNT <> 0

        THROW 51002,
        'Run this procedure without an active transaction.',
        1;

    SET IMPLICIT_TRANSACTIONS OFF;

    -- Validate input parameters.

    IF @SourceRoot IS NULL
        OR LEN(@SourceRoot) = 0
        OR @FilesJson IS NULL
        OR ISJSON(@FilesJson) <> 1
        OR @ReplaceExisting IS NULL

        THROW 51003,
        'Invalid source configuration.',
        1;


    -- ==================================================
    -- 1. READ THE SOURCE FILE INVENTORY
    -- ==================================================

    CREATE TABLE #LoadFiles (

        load_order INT PRIMARY KEY,

        target_table SYSNAME NOT NULL,

        file_name NVARCHAR(260) NOT NULL UNIQUE,

        expected_rows BIGINT NOT NULL,

        row_terminator VARCHAR(10) NOT NULL,

        headers NVARCHAR(MAX) NOT NULL

    );

    INSERT INTO #LoadFiles (
        load_order,
        target_table,
        file_name,
        expected_rows,
        row_terminator,
        headers
    )

    SELECT
        load_order,
        target_table,
        file_name,
        expected_rows,
        row_terminator,
        headers

    FROM OPENJSON(@FilesJson)

    WITH (
        load_order INT,
        target_table SYSNAME,
        file_name NVARCHAR(260),
        expected_rows BIGINT,
        row_terminator VARCHAR(10),
        headers NVARCHAR(MAX) AS JSON
    );


    -- Verify all nine expected tables are represented.

    IF (
        SELECT COUNT(DISTINCT target_table)
        FROM #LoadFiles
    ) <> 9

        THROW 51004,
        'The inventory must contain all nine Bronze tables.',
        1;


    -- Restrict loading to approved Bronze tables.

    IF EXISTS (

        SELECT 1
        FROM #LoadFiles

        WHERE target_table NOT IN (
            'departments',
            'categories',
            'employees',
            'vendors',
            'dates',
            'budgets',
            'claims',
            'reimbursements',
            'anomaly_labels'
        )

        OR expected_rows < 0

        OR file_name LIKE N'%\%'

        OR file_name LIKE N'%/%'

        OR file_name LIKE N'%..%'

        OR file_name NOT LIKE N'%.csv'

        OR row_terminator NOT IN (
            '0x0a', '0x0d0a'
        )

    )

        THROW 51005,
        'Invalid table, filename or source metadata.',
        1;


    DECLARE @FileCount INT;

    SELECT @FileCount = COUNT(*)
    FROM #LoadFiles;

    IF (SELECT MIN(load_order) FROM #LoadFiles) <> 1
        OR
        (SELECT MAX(load_order) FROM #LoadFiles)
            <> @FileCount

        THROW 51006,
        'Invalid source file sequence.',
        1;


    -- ==================================================
    -- 2. INITIALISE ETL EXECUTION VARIABLES
    -- ==================================================

    DECLARE @RunId BIGINT;

    DECLARE @LockResult INT;

    DECLARE @FileIndex INT = 1;

    DECLARE @TableName SYSNAME;

    DECLARE @FileName NVARCHAR(260);

    DECLARE @FullPath NVARCHAR(1000);

    DECLARE @Target NVARCHAR(300);

    DECLARE @Terminator VARCHAR(10);

    DECLARE @ExpectedRows BIGINT;

    DECLARE @BeforeRows BIGINT;

    DECLARE @AfterRows BIGINT;

    DECLARE @RowsLoaded BIGINT;

    DECLARE @TotalRows BIGINT = 0;

    DECLARE @FileStart DATETIME2(3);

    DECLARE @SQL NVARCHAR(MAX);

    DECLARE @ErrorMessage NVARCHAR(2048);


    -- ==================================================
    -- 3. CREATE THE MAIN AUDIT RECORD
    -- ==================================================

    INSERT INTO audit.etl_load_log (
        layer_name,
        table_name,
        source_file,
        start_time,
        load_status
    )

    VALUES (
        'BRONZE',
        'FULL_LOAD',
        @SourceRoot,
        SYSDATETIME(),
        'STARTED'
    );

    SET @RunId = CONVERT(
        BIGINT, SCOPE_IDENTITY()
    );


    BEGIN TRY

        -- ==============================================
        -- 4. START THE FULL-LOAD TRANSACTION
        -- ==============================================

        BEGIN TRANSACTION;

        -- Prevent two runs of this procedure
        -- from loading simultaneously.

        EXEC @LockResult = sys.sp_getapplock

            @Resource = N'ExpenseAnalyticsDB.BronzeLoad',

            @LockMode = 'Exclusive',

            @LockOwner = 'Transaction',

            @LockTimeout = 10000;

        IF @LockResult < 0

            THROW 51007,
            'Another Bronze load is already running.',
            1;


        -- ==============================================
        -- 5. VERIFY SQL TABLES AGAINST CSV HEADERS
        -- ==============================================

        IF EXISTS (

            SELECT 1

            FROM #LoadFiles f

            WHERE (
                SELECT COUNT(*)
                FROM OPENJSON(f.headers)
            ) <> (
                SELECT COUNT(*)
                FROM sys.columns c

                WHERE c.object_id = OBJECT_ID(
                    N'bronze.'
                    + QUOTENAME(f.target_table),
                    N'U'
                )
            )

        )

            THROW 51008,
            'Source and target column counts do not match.',
            1;


        -- Verify column names, positions and Bronze types.

        IF EXISTS (

            SELECT 1

            FROM #LoadFiles f

            CROSS APPLY OPENJSON(f.headers) h

            LEFT JOIN sys.columns c

                ON c.object_id = OBJECT_ID(
                    N'bronze.'
                    + QUOTENAME(f.target_table),
                    N'U'
                )

                AND c.column_id =
                    TRY_CONVERT(INT, h.[key]) + 1

            WHERE c.column_id IS NULL

                OR c.name COLLATE Latin1_General_100_BIN2
                    <>
                    h.value COLLATE Latin1_General_100_BIN2

                OR c.system_type_id <> TYPE_ID('nvarchar')

                OR c.max_length <> -1

                OR c.is_nullable <> 1

        )

            THROW 51009,
            'Source headers or Bronze column definitions differ.',
            1;


        -- ==============================================
        -- 6. PREVENT ACCIDENTAL DUPLICATE LOADS
        -- ==============================================

        IF @ReplaceExisting = 0 AND EXISTS (

            SELECT 1 FROM bronze.departments

            UNION ALL

            SELECT 1 FROM bronze.categories

            UNION ALL

            SELECT 1 FROM bronze.employees

            UNION ALL

            SELECT 1 FROM bronze.vendors

            UNION ALL

            SELECT 1 FROM bronze.dates

            UNION ALL

            SELECT 1 FROM bronze.budgets

            UNION ALL

            SELECT 1 FROM bronze.claims

            UNION ALL

            SELECT 1 FROM bronze.reimbursements

            UNION ALL

            SELECT 1 FROM bronze.anomaly_labels

        )

            THROW 51010,
            'Bronze contains data. Accidental reload prevented.',
            1;


        -- Replace existing raw data only when explicitly
        -- requested by the operator.

        IF @ReplaceExisting = 1

        BEGIN

            TRUNCATE TABLE bronze.anomaly_labels;

            TRUNCATE TABLE bronze.reimbursements;

            TRUNCATE TABLE bronze.claims;

            TRUNCATE TABLE bronze.budgets;

            TRUNCATE TABLE bronze.dates;

            TRUNCATE TABLE bronze.vendors;

            TRUNCATE TABLE bronze.employees;

            TRUNCATE TABLE bronze.categories;

            TRUNCATE TABLE bronze.departments;

        END;


        -- ==============================================
        -- 7. LOOP THROUGH ALL SOURCE FILES
        -- ==============================================

        WHILE @FileIndex <= @FileCount

        BEGIN

            SELECT
                @TableName = target_table,
                @FileName = file_name,
                @ExpectedRows = expected_rows,
                @Terminator = row_terminator

            FROM #LoadFiles

            WHERE load_order = @FileIndex;


            SET @FullPath =
                @SourceRoot + N'\' + @FileName;

            SET @Target =
                N'bronze.' + QUOTENAME(@TableName);

            SET @FileStart = SYSDATETIME();

            SET @BeforeRows = 0;

            SET @AfterRows = 0;


            -- ==========================================
            -- 8. CREATE DYNAMIC BULK INSERT COMMAND
            -- ==========================================

            IF @ExpectedRows > 0

            BEGIN

                SET @SQL =

                    N'SELECT @before = COUNT_BIG(*) FROM '
                    + @Target + N';

                    BULK INSERT ' + @Target + N'

                    FROM ' + N''''

                    + REPLACE(
                        @FullPath,
                        N'''',
                        N''''''
                    )

                    + N'''' + N'

                    WITH (
                        FORMAT = ''CSV'',
                        FIRSTROW = 2,
                        FIELDQUOTE = ''"'',
                        FIELDTERMINATOR = '','',
                        ROWTERMINATOR = '''
                        + @Terminator + N''',
                        CODEPAGE = ''65001'',
                        MAXERRORS = 0,
                        TABLOCK
                    );

                    SELECT @after = COUNT_BIG(*) FROM '
                    + @Target + N';';


                EXEC sys.sp_executesql

                    @SQL,

                    N'@before BIGINT OUTPUT,
                      @after BIGINT OUTPUT',

                    @before = @BeforeRows OUTPUT,

                    @after = @AfterRows OUTPUT;

            END;


            -- ==========================================
            -- 9. VALIDATE EACH FILE LOAD
            -- ==========================================

            SET @RowsLoaded =
                @AfterRows - @BeforeRows;

            IF @RowsLoaded <> @ExpectedRows

            BEGIN

                SET @ErrorMessage = CONCAT(
                    'Row count mismatch in ',
                    @FileName,
                    '. Expected: ',
                    @ExpectedRows,
                    ', Actual: ',
                    @RowsLoaded
                );

                THROW 51011, @ErrorMessage, 1;

            END;


            -- ==========================================
            -- 10. RECORD THE SUCCESSFUL FILE LOAD
            -- ==========================================

            INSERT INTO audit.etl_load_log (
                run_id,
                layer_name,
                table_name,
                source_file,
                start_time,
                end_time,
                rows_loaded,
                load_status
            )

            VALUES (
                @RunId,
                'BRONZE',
                @TableName,
                @FileName,
                @FileStart,
                SYSDATETIME(),
                @RowsLoaded,
                'SUCCESS'
            );


            SET @TotalRows =
                @TotalRows + @RowsLoaded;

            PRINT CONCAT(
                'Loaded: ',
                @FileName,
                ' | Rows: ',
                @RowsLoaded
            );

            SET @FileIndex =
                @FileIndex + 1;

        END;


        -- ==============================================
        -- 11. FINALISE THE MAIN AUDIT RECORD
        -- ==============================================

        UPDATE audit.etl_load_log

        SET
            end_time = SYSDATETIME(),
            rows_loaded = @TotalRows,
            load_status = 'SUCCESS'

        WHERE load_id = @RunId;


        COMMIT TRANSACTION;

        PRINT 'BRONZE FULL LOAD COMPLETED';


        SELECT
            load_id AS RunId,
            load_status AS LoadStatus,
            rows_loaded AS TotalRowsLoaded,

            DATEDIFF_BIG(
                MILLISECOND,
                start_time,
                end_time
            ) / 1000.0 AS DurationSeconds

        FROM audit.etl_load_log

        WHERE load_id = @RunId;


    END TRY

    BEGIN CATCH

        SET @ErrorMessage = LEFT(
            CONCAT(
                'File: ',
                COALESCE(@FileName, '(preflight)'),
                ' | ',
                ERROR_MESSAGE()
            ),
            2048
        );

        -- Roll back all uncommitted source records.

        IF XACT_STATE() <> 0

            ROLLBACK TRANSACTION;


        -- Preserve the main failure log outside
        -- the rolled-back ingestion transaction.

        UPDATE audit.etl_load_log

        SET
            end_time = SYSDATETIME(),
            rows_loaded = 0,
            load_status = 'FAILED',
            error_message = @ErrorMessage

        WHERE load_id = @RunId;


        THROW;

    END CATCH;

END;
GO
