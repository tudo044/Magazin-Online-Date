# Progress

## Done
- Project structure and virtual environment
- Dataset download script (`python -m src.download`)
- SQLite loader and query helper (`python -m src.database`)
- Dataset downloaded and loaded into `data/retail.db` (1,067,371 rows)
- Inspection notebook `01_load_and_inspect.ipynb`
- Cleaning module `src/cleaning.py` and notebook `02_cleaning.ipynb`: `sales` table (997,177 rows) and `cancellations` table (17,915 rows)
- SQL queries for monthly sales, countries, products, weekday and hour, order values, customers and cancellations
- Analysis module `src/analysis.py` with RFM scores and segments
- Six charts in `reports/figures/` (`src/charts.py`)
- One-command pipeline `python -m src.pipeline`
- Notebooks `03_exploratory_analysis.ipynb` and `04_customer_segments.ipynb`, executed
- README with problem, data, approach, results, how to run and limitations

## Findings from the first look
- 243,007 rows without a customer ID, 4,382 without a description
- 34,335 exact duplicate rows
- 19,494 cancellation rows (8,292 invoices starting with `C`), 22,950 rows with negative quantity
- 6,207 rows with a price of zero or less
- Invoices from 2009-12-01 to 2011-12-09; 5,942 customers, 5,305 products, 43 countries

## Decisions
- Rows without a customer ID are kept for revenue, products and time patterns, and left out of the customer analysis
- Postage, fees, adjustments and gift vouchers are not products and are removed
- A sale that was cancelled later is removed, matched on customer, product and quantity
- Cancellation rate is cancelled value divided by kept plus cancelled value
- RFM segments use recency and frequency quintile scores

## Key numbers after cleaning
- Net revenue £19.0M, 39,251 orders, 5,839 identified customers, median order £299.70
- UK 85% of revenue; November is the peak month in both years
- Jan to Nov 2011 revenue +2% vs 2010, orders -4%
- Champions: 25% of customers, 70% of revenue; top 20% of customers: 77% of revenue
- At risk: 825 customers, 9% of revenue
- Cancelled share of ordered value: about 2% in a typical month, 3.6% overall

## Ideas for later
- Cohort retention by month of first purchase
- Clustering customers (k-means on scaled RFM) to compare with the rule-based segments
- Market basket analysis on products bought together
