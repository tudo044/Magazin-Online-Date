# Online Retail II: sales and customer analysis

An end-to-end analysis of two years of transactions from a UK online gift shop: from the raw Excel file, through a SQLite database and a cleaning pipeline, to charts, customer segments and conclusions a business could act on.

## The problem

The shop sells giftware, mostly to wholesalers. The questions are simple and practical:

- How do sales change over the year?
- Which countries and products bring in the money?
- When do customers place orders?
- Which customers matter most, and which ones are slipping away?

## The data

[Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii) from the UCI Machine Learning Repository: 1,067,371 invoice lines between 1 December 2009 and 9 December 2011, with invoice number, product code and description, quantity, unit price (GBP), invoice date, customer ID and country.

What the raw data looks like:

| Issue | Rows |
|---|---|
| Missing customer ID | 243,007 |
| Exact duplicate rows | 34,335 |
| Cancellation lines (invoice starts with `C`) | 19,494 |
| Negative quantity | 22,950 |
| Price zero or negative | 6,207 |

## Approach

1. **Load.** `src/download.py` downloads the dataset, `src/database.py` reads both Excel sheets and writes them into a SQLite table `raw_transactions`.
2. **Clean.** `src/cleaning.py` builds two tables, `sales` and `cancellations`:

   | Step | Rows removed |
   |---|---|
   | Exact duplicates | 34,335 |
   | Cancellations moved to their own table | 19,104 |
   | Postage, fees, manual adjustments, gift vouchers | 4,612 |
   | Non-positive quantity (warehouse corrections) | 3,391 |
   | Non-positive price | 2,572 |
   | Sales that were cancelled later | 6,180 |

   997,177 rows (93%) are kept. Rows without a customer ID stay in `sales` because they are real sales, and are only left out of the customer analysis. A cancelled sale is found by matching each cancellation to the most recent earlier sale with the same customer, product and quantity (`pd.merge_asof`). This removes, for example, an order of 80,995 units that was cancelled 12 minutes later and would otherwise add £168k of revenue that never happened.
3. **Explore.** The questions are written as SQL queries in `sql/` and run on the clean tables with `pd.read_sql`. pandas does the reshaping, matplotlib and seaborn draw the charts.
4. **Segment customers.** Each customer gets an RFM profile (recency, frequency, monetary value), quintile scores from 1 to 5 and a segment based on recency and frequency.

## Key results

Net revenue after cleaning is **£19.0M** from **39,251 orders** and **5,839 identified customers**. The median order is **£299.70**.

![Monthly revenue](reports/figures/01_monthly_revenue.png)

- **Strong seasonality.** Revenue climbs from September and peaks in November (£1.40M in 2010, £1.44M in 2011), about twice the level of a typical spring month. September to November brought in 41% of the January to November 2011 revenue.
- **Flat growth.** January to November 2011 revenue was 2% higher than the same months of 2010 (£8.61M vs £8.43M), while the number of orders fell 4%: slightly fewer but larger orders.

![Countries outside the UK](reports/figures/02_top_countries_outside_uk.png)

- **The UK is 85% of revenue.** Outside it, EIRE (£606k) and the Netherlands (£546k) lead, but from only 3 and 22 customers. Their average order value (£1,053 and £2,553, against £452 in the UK) points to a few wholesale accounts.

![Top products](reports/figures/03_top_products.png)

- **A long tail of products.** The top 10 of 4,887 products make up 8% of revenue, and it takes 1,051 products to reach 80%. The Regency cakestand (£323k) and the white hanging heart T-light holder (£249k) lead.

![Orders by weekday and hour](reports/figures/04_orders_by_weekday_and_hour.png)

- **Orders follow office hours.** 78% of orders are placed between 10:00 and 15:59, with the peak at 12:00. Saturday has only 30 orders in two years, so the shop is effectively closed on Saturdays; Sunday trading is normal.

![RFM segments](reports/figures/05_rfm_segments.png)

- **Champions carry the business.** 25% of customers (1,465) are Champions and bring in 70% of the revenue. 825 customers are **At risk**: they ordered often (median 4 orders) but not for about a year (median 373 days), and they account for 9% of revenue. They are the natural target for a win-back campaign.

![Revenue concentration](reports/figures/06_revenue_concentration.png)

- **Revenue is concentrated.** The top 10% of customers bring 63% of the revenue and the top 20% bring 77%. 72% of customers ordered more than once.
- **Cancellations are small.** About 2% of the ordered value is cancelled in a typical month (3.6% over the whole period, pushed up by two very large cancelled orders in January and December 2011).

## How to run

Requires Python 3.11 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate          # on macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.pipeline
```

`src.pipeline` downloads the data, builds `data/retail.db`, cleans it, saves the charts to `reports/figures/` and prints the key numbers. The steps can also be run on their own:

```bash
python -m src.download
python -m src.database
python -m src.cleaning
```

Then open the notebooks in order with `jupyter notebook notebooks/`.

## Project structure

```
data/                 raw Excel file and SQLite database (not in git)
notebooks/            01 inspect, 02 clean, 03 explore, 04 customer segments
reports/figures/      charts used in this README
sql/                  the SQL queries behind the analysis
src/
  download.py         downloads the dataset
  database.py         loads the Excel into SQLite, runs queries
  cleaning.py         cleaning rules, builds the sales and cancellations tables
  analysis.py         aggregations, RFM scores and segments
  charts.py           chart functions
  pipeline.py         runs everything end to end
```

## Limitations

- **Missing customers.** 23% of the clean rows (14% of revenue) have no customer ID, so the customer analysis covers only part of the business.
- **Cancellation matching is approximate.** A cancellation is matched only when customer, product and quantity are identical. Partial cancellations and cancellations without a customer ID cannot be linked to a sale.
- **December 2011 is incomplete.** The data ends on 9 December 2011, so that month is not comparable with the others.
- **Revenue is not profit.** The data has prices but no costs, discounts at order level or shipping costs.
- **RFM rules are a choice.** The segment thresholds are a common convention, not something learned from the data. A clustering method or a churn model would be the next step.
- **Country is the billing country**, and 12 customers appear with more than one country.
