Business Questions and Analytical Approach
Objective: Identify the key business questions that management, the finance department and the audit team want to answer using the Expense & Reimbursement Analytics System.

For each business question, we will identify the required tables, columns, analytical approach and business purpose.
1. What is the total claimed expense?
Tables used: Claims

Required columns: claim_id, claimed_amount

Answer: Calculate the sum of the claimed amount across all expense records to determine the total expenditure claimed by employees.

Calculation: SUM(claimed_amount)

Business purpose: Helps management understand the overall financial expenditure requested by employees.
2. Which department spends the most money?
Tables used: Claims, Employees, Departments

Required columns: employee_id, department_id, department_name, claimed_amount

Answer: Join the three tables, group the expense records by department, calculate the total claimed amount for each department and arrange the results in descending order.

Calculation: Total claimed amount grouped by department.

Business purpose: Helps management identify high-spending departments and opportunities for cost reduction.
3. What are the monthly and yearly expense trends?
Tables used: Claims, Dates

Required columns: claim_date, claimed_amount, month, year

Answer: Group expense records by month and year and calculate the total claimed amount for each period. Compare expenditure across different periods to identify increasing, decreasing and seasonal spending patterns.

Calculation: Total claimed amount grouped by month and year.

Business purpose: Helps the finance department forecast future expenses and improve financial planning.
4. Which expense categories contribute the most expenditure?
Tables used: Claims, Categories

Required columns: category_id, category_name, claimed_amount

Answer: Join the Claims and Categories tables, calculate total expenditure for each expense category and rank the categories from highest to lowest expenditure.

Calculation:
\[
\text{Category Contribution}=
\frac{\text{Category Expense}}{\text{Total Expense}}\times100
\]

Business purpose: Identifies major cost drivers such as travel, accommodation, meals and office supplies.
5. What percentage of claims are approved or rejected?
Tables used: Claims

Required columns: claim_id, claim_status

Answer: Count the total number of claims and calculate the percentage of claims with approved and rejected statuses.

Calculation:
\[
\text{Approval Rate}=
\frac{\text{Approved Claims}}{\text{Total Claims}}\times100
\]

\[
\text{Rejection Rate}=
\frac{\text{Rejected Claims}}{\text{Total Claims}}\times100
\]

Business purpose: Helps management evaluate the effectiveness of the expense approval process and employee compliance.
6. What is the average reimbursement turnaround time?
Tables used: Claims, Reimbursements

Required columns: claim_id, submission_date, payment_date, payment_status

Answer: Calculate the number of days between claim submission and reimbursement payment for each paid claim. Calculate the average of these durations.

Calculation:
\[
\text{Turnaround Time}=
\text{Payment Date}-\text{Submission Date}
\]

SQL functions: DATEDIFF(), AVG()

Business purpose: Helps the finance department measure reimbursement processing efficiency and identify payment delays.
7. How much approved reimbursement remains unpaid?
Tables used: Reimbursements, Claims (if approval information is stored in Claims)

Required columns: claim_id, approved_amount, paid_amount, payment_status

Answer: Identify approved claims and calculate the difference between the approved reimbursement amount and the amount already paid, including partially paid claims.

Calculation:
\[
\text{Outstanding Reimbursement}=
\text{Approved Amount}-\text{Paid Amount}
\]

Business purpose: Helps the finance department monitor outstanding financial liabilities and manage cash flow.
8. Which departments exceed their planned budgets?
Tables used: Claims, Employees, Departments, Budgets

Required columns: employee_id, department_id, department_name, approved_amount, budget_amount, month, year

Answer: Calculate the total approved expenditure for each department and compare it with its allocated budget for the corresponding period. Identify departments where expenditure exceeds the allocated budget.

Calculation:
\[
\text{Budget Variance}=
\text{Actual Expense}-\text{Budget Amount}
\]

\[
\text{Budget Utilization}=
\frac{\text{Actual Expense}}{\text{Budget Amount}}\times100
\]

Business purpose: Helps management control overspending and improve departmental budget allocation.
9. Which employees frequently violate company policies?
Tables used: Claims, Employees

Required columns: employee_id, employee_name, claim_id, policy_violation_flag

Answer: Identify claims flagged for policy violations, group them by employee and calculate the number and percentage of violations for each employee.

Calculation:
\[
\text{Violation Rate}=
\frac{\text{Employee's Flagged Claims}}{\text{Employee's Total Claims}}\times100
\]

Business purpose: Helps the compliance team identify repeated policy violations and employees requiring additional review or training.
10. Which expense records show suspicious duplicate patterns?
Tables used: Claims

Required columns: claim_id, employee_id, expense_date, claimed_amount, category_id, vendor_id, receipt_number (if available)

Answer: Identify expense records with matching combinations of employee ID, expense date, claimed amount, vendor or receipt number. Flag potentially duplicated claims for further investigation.

SQL concepts: GROUP BY, HAVING, COUNT(), ROW_NUMBER()

Business purpose: Helps the audit team detect potential duplicate submissions, prevent unnecessary payments and reduce financial risk.

Note: A flagged duplicate is a suspicious record, not confirmed fraud.
11. Which vendors receive the highest expenditure?
Tables used: Claims, Vendors

Required columns: vendor_id, vendor_name, claimed_amount, claim_id

Answer: Join the Claims and Vendors tables, calculate total claimed expenditure associated with each vendor and rank vendors in descending order of expenditure.

Calculation: Total claimed amount grouped by vendor.

Business purpose: Helps management identify major vendors, negotiate better pricing and monitor vendor dependency.
12. How do spending and reimbursement patterns vary across locations?
Tables used: Claims, Employees, Reimbursements

Required columns: employee_id, location, claimed_amount, paid_amount, submission_date, payment_date

Answer: Group expense and reimbursement records by employee location. Compare total claimed expenses, total reimbursed amounts, average claim amounts and reimbursement turnaround times across locations.

Key metrics: Total claimed expense, total reimbursed amount, average expense and average reimbursement turnaround time.

Business purpose: Helps management identify geographical spending differences, regional operational costs and reimbursement processing inefficiencies.