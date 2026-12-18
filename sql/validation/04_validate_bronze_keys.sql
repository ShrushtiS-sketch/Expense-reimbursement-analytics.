/*
====================================================
Purpose: Validate Bronze identifiers and relationships
====================================================
*/

USE ExpenseAnalyticsDB;
GO

-- 1. Missing claim IDs
SELECT
    'Missing claim IDs' AS CheckName,
    COUNT_BIG(*) AS ErrorCount
FROM bronze.claims
WHERE NULLIF(LTRIM(RTRIM(claim_id)), '') IS NULL

UNION ALL

-- 2. Duplicate claim IDs
SELECT
    'Duplicate claim IDs',
    COUNT_BIG(claim_id) - COUNT_BIG(DISTINCT claim_id)
FROM bronze.claims

UNION ALL

-- 3. Missing employee master IDs
SELECT
    'Missing employee master IDs',
    COUNT_BIG(*)
FROM bronze.employees
WHERE NULLIF(LTRIM(RTRIM(employee_id)), '') IS NULL

UNION ALL

-- 4. Duplicate employee master IDs
SELECT
    'Duplicate employee master IDs',
    COUNT_BIG(employee_id) - COUNT_BIG(DISTINCT employee_id)
FROM bronze.employees

UNION ALL

-- 5. Missing employee IDs in claims
SELECT
    'Missing claim employee IDs',
    COUNT_BIG(*)
FROM bronze.claims
WHERE NULLIF(LTRIM(RTRIM(employee_id)), '') IS NULL

UNION ALL

-- 6. Invalid employee references
SELECT
    'Claims without valid employees',
    COUNT_BIG(*)
FROM bronze.claims c
WHERE NOT EXISTS (
    SELECT 1
    FROM bronze.employees e
    WHERE e.employee_id = c.employee_id
)

UNION ALL

-- 7. Invalid category references
SELECT
    'Claims without valid categories',
    COUNT_BIG(*)
FROM bronze.claims c
WHERE NOT EXISTS (
    SELECT 1
    FROM bronze.categories cat
    WHERE cat.category_id = c.category_id
)

UNION ALL

-- 8. Invalid vendor references
SELECT
    'Invalid vendor references',
    COUNT_BIG(*)
FROM bronze.claims c
WHERE NULLIF(LTRIM(RTRIM(c.vendor_id)), '') IS NOT NULL
AND NOT EXISTS (
    SELECT 1
    FROM bronze.vendors v
    WHERE v.vendor_id = c.vendor_id
)

UNION ALL

-- 9. Invalid department references
SELECT
    'Employees without valid departments',
    COUNT_BIG(*)
FROM bronze.employees e
WHERE NOT EXISTS (
    SELECT 1
    FROM bronze.departments d
    WHERE d.department_id = e.department_id
)

UNION ALL

-- 10. Invalid reimbursement references
SELECT
    'Reimbursements without valid claims',
    COUNT_BIG(*)
FROM bronze.reimbursements r
WHERE NOT EXISTS (
    SELECT 1
    FROM bronze.claims c
    WHERE c.claim_id = r.claim_id
);
GO