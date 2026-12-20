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

## 2. Leave request turnaround

**Question**  
Which department has the highest share of late decisions, and which department has the most open requests past the target?

**Data and method**

- `leave/generate.py` creates a fictional employee roster and a simulated 2025 request log. The timing patterns are assumptions for an exercise. No employee data came from the Java application or a real employer.
- `leave/requests.csv` contains 5,075 rows. The unique key is request_id. The script checks for conflicting IDs before SQL removes 75 identical repeats. The join uses employee_id to locate each department in `leave/employees.csv`.
- `leave/review.sql` uses CTEs, a join, conditional aggregation and DENSE_RANK to compare departments at 24, 48 and 72 elapsed hours. Weekends count. A decision made exactly at the target is on time.
- `leave/analyze.py` checks SQL totals against independent pandas calculations. Run `py leave/analyze.py` to rebuild this case alone.
- `leave/performance.csv` contains all three targets. Filter to one target before adding counts. `leave/open_over_48h.csv` lists the 24 overdue requests at the default target, oldest first.

**What the 48-hour target shows**

Of 5,000 distinct requests, 4,954 had a decision and 46 were open at midnight on 1 January 2026. Operations had the highest late rate, 395 out of 937 decisions (42.2%). Engineering had the most overdue open requests, seven out of 24 across the company. A manager could start by following up on those seven items and then look at where Operations reviews spend time waiting.

**Try it yourself**  
Switch to the 24-hour target. There should be 34 overdue open requests. Switch to 72 hours to see 21. Explain why a longer target changes the late count even though nobody has processed another request.

## Interview practice in Tenglish

**UPI lo average payment taggina total value ela perigindi?**  
Oka payment average amount 7.2% taggindi. Kaani payments count 28.7% perigindi. Anduke total value 19.4% perigindi. Ee rendu percentages ni direct ga add cheyyakudadhu. Volume ratio ni average amount ratio tho multiply cheyyali.

**Operations lo delay rate ekkuva, Engineering lo overdue requests ekkuva. Renduu ela correct?**  
Delay rate kosam already decision vachina requests ni chustham. Overdue count kosam inka decision raani requests lo 48 hours daatinavi chustham. Oka metric past performance gurinchi cheptundi. Inkoti ippudu follow-up cheyyalsina work ni chupistundi.

Before using these case studies in an application, reproduce both results, make a change you understand, and describe your own contribution accurately. One useful extension is to split late decisions by leave type and check whether the department ranking changes.
