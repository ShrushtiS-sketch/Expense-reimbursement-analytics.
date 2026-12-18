/*
========================================================
Project: Expense & Reimbursement Analytics System
Script: Database Creation
Purpose: Create the project database
========================================================
*/

USE master;
GO

IF DB_ID(N'ExpenseAnalyticsDB') IS NULL
BEGIN

    CREATE DATABASE ExpenseAnalyticsDB;

    PRINT 'ExpenseAnalyticsDB created successfully';

END
ELSE
BEGIN

    PRINT 'ExpenseAnalyticsDB already exists';

END;
GO

USE ExpenseAnalyticsDB;
GO

SELECT DB_NAME() AS CurrentDatabase;
GO