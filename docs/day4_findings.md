# Day 4 — Exploratory Data Analysis

## Objective

Validate the synthetic expense dataset and identify financial and operational patterns before scaling the data generation process.

## Dataset Configuration

- Total expense claims: 100,000
- Total employees: 30,000
- Data source: V2 synthetic expense generator
- Tools: Python, Pandas, NumPy, Matplotlib and Seaborn

## Data Quality Validation

- Row count validation: [Result]
- Primary key validation: [Result]
- Foreign key validation: [Result]
- Missing value analysis: [Result]
- Date and amount validation: [Result]

## Key Performance Indicators

| KPI | Actual result |
|---|---|
| Total claimed expense | |
| Average claim amount | |
| Median claim amount | |
| Approval rate | |
| Rejection rate | |
| Average submission delay | |
| Average time to first payment | |

## Business Findings

1. The highest spending period was [month and year].
2. The highest spending department was [department].
3. The largest expense category was [category].
4. Annual expenditure showed [observed trend].
5. Seasonal spending patterns were [observed pattern].
6. Employees took an average of [number] days to submit expense claims.
7. The average time to first reimbursement was [number] days.

## Business Recommendations

- Consider allocating additional funds during verified high-spending periods.
- Compare departmental expenses against budgets and employee counts.
- Investigate delayed expense submissions and reimbursement processing.
- Review suspicious claims without automatically classifying them as fraud.

## Limitations

The dataset is synthetic and does not represent actual company transactions. Observed business patterns reflect the assumptions implemented in the generator.

The reimbursement turnaround KPI measures time to first payment rather than full settlement.

## Conclusion

The exploratory data analysis provides a foundation for subsequent large-scale data generation, SQL Server ingestion, financial analytics and Power BI dashboard development.