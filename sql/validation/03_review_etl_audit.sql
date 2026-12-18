/*
====================================================
Project: Expense & Reimbursement Analytics System
Purpose: ETL Audit Monitoring and Performance Analysis
====================================================
*/

USE ExpenseAnalyticsDB;
GO

-- 1. Full-load execution history

SELECT
    load_id AS RunID,
    start_time,
    end_time,
    rows_loaded,
    load_status,
    DATEDIFF_BIG(
        MILLISECOND, start_time, end_time
    ) / 1000.0 AS DurationSeconds,
    error_message
FROM audit.etl_load_log
WHERE table_name = 'FULL_LOAD'
ORDER BY load_id DESC;


-- 2. Identify the latest successful execution

DECLARE @LatestRunID BIGINT;

SELECT @LatestRunID = MAX(load_id)
FROM audit.etl_load_log
WHERE table_name = 'FULL_LOAD'
    AND layer_name = 'BRONZE'
    AND load_status = 'SUCCESS';


-- 3. File-level ingestion performance

SELECT
    run_id,
    table_name,
    source_file,
    rows_loaded,
    load_status,
    DATEDIFF_BIG(
        MILLISECOND, start_time, end_time
    ) / 1000.0 AS DurationSeconds
FROM audit.etl_load_log
WHERE run_id = @LatestRunID
ORDER BY load_id;


-- 4. Table-level performance summary

SELECT
    table_name,
    COUNT(*) AS FilesLoaded,
    SUM(rows_loaded) AS TotalRowsLoaded,
    CAST(
        SUM(
            DATEDIFF_BIG(
                MILLISECOND, start_time, end_time
            )
        ) / 1000.0
        AS DECIMAL(18,2)
    ) AS DurationSeconds
FROM audit.etl_load_log
WHERE run_id = @LatestRunID
    AND load_status = 'SUCCESS'
GROUP BY table_name
ORDER BY TotalRowsLoaded DESC;


-- 5. Overall ingestion throughput

SELECT
    load_id AS RunID,
    rows_loaded AS TotalRowsLoaded,
    DATEDIFF_BIG(
        MILLISECOND, start_time, end_time
    ) / 1000.0 AS DurationSeconds,

    CAST(
        rows_loaded * 1000.0 /
        NULLIF(
            DATEDIFF_BIG(
                MILLISECOND, start_time, end_time
            ), 0
        )
        AS DECIMAL(18,2)
    ) AS RowsPerSecond

FROM audit.etl_load_log
WHERE load_id = @LatestRunID;


-- 6. Database storage information

SELECT
    name AS FileName,
    type_desc AS FileType,
    CAST(
        size * 8.0 / 1024
        AS DECIMAL(18,2)
    ) AS AllocatedSizeMB
FROM sys.database_files;

GO