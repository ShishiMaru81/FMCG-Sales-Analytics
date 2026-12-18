# Bangladesh FMCG sales review

An AI-assisted portfolio simulation for sales reporting practice. All records are synthetic. No CCI data, policies or actual results are represented.

## Start here

Open Dashboard.html in current Chrome or Edge, offline. Change region and period. The chart always shows the selected region's full year for context. The other panels follow both filters. The exception selector controls the review list and CSV export. All records exports the entire current slice.

**Try Chattogram in September.** Sales were BDT 1,108,200 against BDT 1,770,174. Visit reach fell from 112/120 in August to 75/120. Compare conversion and outlet coverage before considering an intervention. The generator deliberately models reduced visits in this period and a small set of August bulk orders in Dhaka.

## Power BI

Extract the complete archive before opening Sales.pbip in Power BI Desktop with project support. Refresh to populate the embedded Power Query table. No credentials or external data source are needed. The source project includes an M import, 13 DAX measures, five cards, two charts and a distributor table. JSON syntax, field references and embedded rows were checked. Desktop rendering and DAX evaluation are unverified. The HTML dashboard works independently.

Fallback: import Checked.csv into Power BI as Fact. Keep the first six fields as text and the rest as whole numbers. Copy measures from Measures.txt one at a time. Plot Month against Sales BDT and Target BDT, filter by Region and use Distributor for breakdowns. Check annual sales of 80,191,680 and payout of 183,246.60 before using the result.

## Reproduce

Run python build.py with Python 3.10+ in the extracted directory. No third-party packages are needed. This regenerates the data, SQL, dashboard and Power BI project, overwriting generated files. Back up edits first. To change the SQL logic edit the sql variable in build.py. The script checks unique keys, category sums, sales arithmetic and distributor reconciliation.

- Checked.csv has one row per outlet and month. Plan and Visits are scheduled and completed calls. Water, Juice and Soda are cases priced at BDT 240, 600 and 420. Revenue and Target are BDT. Active means a buying outlet. Missing is an active outlet with zero scheduled calls. Abnormal and Spike use the thresholds in the dashboard.
- Monthly.csv contains 48 regional totals. Payouts.csv has 96 distributor-month rows. Rate is in percentage points. Multiply Actual by Rate and divide by 100. Incentives are hypothetical. The example only models distributor payouts.
- analysis.sql uses SQLite window functions. The first 14 fields of Checked.csv form the Sales input. build.py creates this input table in memory.
- For an Excel cross-check, open Checked.csv and make a PivotTable with Region and Month as rows and sums of Revenue and Target as values. Calculate attainment from the totals. Distinct annual buyers cannot be obtained by adding monthly counts.
- Visit flags and spikes are review candidates. Low baselines can produce false positives. Fixed prices, static assignments, zero returns and one year of history limit interpretation.
