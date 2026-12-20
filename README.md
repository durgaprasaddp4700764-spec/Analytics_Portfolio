# Data analytics portfolio

Open **Dashboard.html** in a browser. Both reports work offline. Switch between **Payment trends** and **Leave requests**. Expand the table below a chart to check the numbers.

## Run the analysis

The dashboard is already built. To reproduce the results, use Python 3.11 or 3.12 with pandas. SQLite comes with Python. On Windows, open a terminal in this folder and run the following commands.

```powershell
py -m pip install -r requirements.txt
py build.py
```

On macOS or Linux, use `python3` in place of `py`. The build refreshes the output CSVs and Dashboard.html. Keep the two input folders, the template and the script together. The inputs are already included.

## 1. UPI and IMPS transaction trends

**Question**  
Did the total value of payments change because people made more transactions, because the average transaction was larger, or both?

**How the analysis works**

- The source file, `payments/npci.csv`, has one row per payment system per quarter. Dates are quarter starts. NPCI reports volume in millions of transactions and value in billions of rupees.
- `payments/analyze.py` tests for duplicates, gaps and nonpositive values. It compares the first 12 quarters with the annual totals to catch data entry errors. Small differences are possible because the published figures are rounded.
- Average payment in rupees equals value in billions multiplied by 1,000 and divided by volume in millions. A four-quarter lag compares like periods. The first four quarters have no year-over-year comparison.
- `payments/trends.csv` provides all measures. Growth fields are percentages. For example, 28.7 means 28.7%.

**What changed in October–December 2025 compared with the same period in 2024?**

| System | Transaction count | Total value | Average payment |
| --- | ---: | ---: | ---: |
| UPI | +28.7% | +19.4% | −7.2% |
| IMPS | −12.4% | +7.3% | +22.5% |

UPI processed more payments at a lower average amount. IMPS processed fewer payments, but the larger average amount pushed total value higher. A payments team planning processing capacity should monitor transaction counts alongside rupee totals. These aggregates cannot identify specific customer groups or explain the cause of the changes.

**Sources**

The two reports come from the National Payments Corporation of India (NPCI). Each uses row 4 for IMPS and row 9 for UPI. The source column maps each observation to a report.

- [A. NPCI retail payments statistics, September 2025](https://www.npci.org.in/uploads/Retail_Payments_Statistics_Sep25_f79e09d07c.pdf) supplies the 12 quarters from April 2022 through March 2025.
- [B. NPCI retail payments statistics, FY 2025–26 through Q3](https://www.npci.org.in/uploads/RETAIL_PAYMENTS_STATISTICS_1_xlsx_de91fc7ec0.pdf) supplies April through December 2025 and the fiscal-year totals for validation.

**Try it yourself**  
Calculate the average UPI payment for October–December 2025 from the raw figures. The result should be approximately ₹1,299. Explain why dividing payment value by transaction count requires a unit conversion.

