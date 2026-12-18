
USE ExpenseAnalyticsDB;
GO

DECLARE @Reconciliation TABLE (
    TableName NVARCHAR(128),
    SourceRows BIGINT,
    TargetRows BIGINT
);

INSERT INTO @Reconciliation (
    TableName, SourceRows, TargetRows
)
SELECT N'departments', 10, COUNT_BIG(*) FROM bronze.[departments]
UNION ALL
SELECT N'categories', 9, COUNT_BIG(*) FROM bronze.[categories]
UNION ALL
SELECT N'employees', 30000, COUNT_BIG(*) FROM bronze.[employees]
UNION ALL
SELECT N'vendors', 2000, COUNT_BIG(*) FROM bronze.[vendors]
UNION ALL
SELECT N'dates', 1186, COUNT_BIG(*) FROM bronze.[dates]
UNION ALL
SELECT N'budgets', 360, COUNT_BIG(*) FROM bronze.[budgets]
UNION ALL
SELECT N'claims', 1000000, COUNT_BIG(*) FROM bronze.[claims]
UNION ALL
SELECT N'reimbursements', 934098, COUNT_BIG(*) FROM bronze.[reimbursements]
UNION ALL
SELECT N'anomaly_labels', 5000, COUNT_BIG(*) FROM bronze.[anomaly_labels];

SELECT
    TableName,
    SourceRows,
    TargetRows,
    TargetRows - SourceRows AS Difference,
    CASE
        WHEN SourceRows = TargetRows THEN 'PASS'
        ELSE 'FAIL'
    END AS ValidationResult
FROM @Reconciliation
ORDER BY TableName;

IF EXISTS (
    SELECT 1
    FROM @Reconciliation
    WHERE SourceRows <> TargetRows
)
    THROW 51001, 'Bronze row reconciliation failed.', 1;
GO
