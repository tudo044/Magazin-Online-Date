import pandas as pd

from src.database import DB_PATH, run_sql_file

WEEKDAY_NAMES = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
SEGMENT_ORDER = ["Champions", "Loyal", "Promising", "Needs attention", "At risk", "Hibernating"]


def monthly_sales(db_path=DB_PATH):
    months = run_sql_file("monthly_sales.sql", db_path)
    months["month"] = pd.to_datetime(months["month"])
    months["average_order_value"] = (months["revenue"] / months["orders"]).round(2)
    return months


def country_sales(db_path=DB_PATH):
    countries = run_sql_file("country_sales.sql", db_path)
    countries["revenue_share"] = (countries["revenue"] / countries["revenue"].sum()).round(4)
    return countries


def top_products(limit=10, db_path=DB_PATH):
    return run_sql_file("top_products.sql", db_path).head(limit)


def orders_by_weekday_and_hour(db_path=DB_PATH):
    sales = run_sql_file("sales_by_weekday_and_hour.sql", db_path)
    table = sales.pivot(index="weekday", columns="hour", values="orders").fillna(0).astype(int)
    table = table.reindex(range(7), fill_value=0)
    table.index = WEEKDAY_NAMES
    return table.loc[WEEKDAY_NAMES[1:] + WEEKDAY_NAMES[:1]]


def order_values(db_path=DB_PATH):
    orders = run_sql_file("order_values.sql", db_path)
    orders["invoice_date"] = pd.to_datetime(orders["invoice_date"])
    return orders


def monthly_cancellations(db_path=DB_PATH):
    months = run_sql_file("monthly_cancellations.sql", db_path)
    months["month"] = pd.to_datetime(months["month"])
    ordered_value = months["sold_value"] + months["cancelled_value"]
    months["cancelled_share"] = (months["cancelled_value"] / ordered_value).round(4)
    return months


def customer_summary(db_path=DB_PATH):
    customers = run_sql_file("customer_summary.sql", db_path)
    customers["customer_id"] = customers["customer_id"].astype(int)
    customers["first_purchase"] = pd.to_datetime(customers["first_purchase"])
    customers["last_purchase"] = pd.to_datetime(customers["last_purchase"])
    return customers


def score_in_quintiles(values, higher_is_better=True):
    ranks = values.rank(method="first", ascending=higher_is_better)
    return pd.qcut(ranks, 5, labels=[1, 2, 3, 4, 5]).astype(int)


def segment_name(recency_score, frequency_score):
    if recency_score >= 4 and frequency_score >= 4:
        return "Champions"
    if recency_score >= 3 and frequency_score >= 3:
        return "Loyal"
    if recency_score >= 4:
        return "Promising"
    if recency_score <= 2 and frequency_score >= 3:
        return "At risk"
    if recency_score <= 2:
        return "Hibernating"
    return "Needs attention"


def rfm_table(customers):
    snapshot = customers["last_purchase"].max().normalize() + pd.Timedelta(days=1)
    rfm = pd.DataFrame({
        "customer_id": customers["customer_id"],
        "recency_days": (snapshot - customers["last_purchase"]).dt.days,
        "frequency": customers["orders"],
        "monetary": customers["revenue"],
    })
    rfm["recency_score"] = score_in_quintiles(rfm["recency_days"], higher_is_better=False)
    rfm["frequency_score"] = score_in_quintiles(rfm["frequency"])
    rfm["monetary_score"] = score_in_quintiles(rfm["monetary"])
    rfm["segment"] = [
        segment_name(recency, frequency)
        for recency, frequency in zip(rfm["recency_score"], rfm["frequency_score"])
    ]
    return rfm


def segment_summary(rfm):
    summary = rfm.groupby("segment").agg(
        customers=("customer_id", "count"),
        median_recency_days=("recency_days", "median"),
        median_orders=("frequency", "median"),
        revenue=("monetary", "sum"),
    )
    summary["customer_share"] = (summary["customers"] / summary["customers"].sum()).round(4)
    summary["revenue_share"] = (summary["revenue"] / summary["revenue"].sum()).round(4)
    return summary.reindex(SEGMENT_ORDER)


def revenue_concentration(customers):
    revenue = customers["revenue"].sort_values(ascending=False).reset_index(drop=True)
    return pd.DataFrame({
        "customer_share": (revenue.index + 1) / len(revenue),
        "revenue_share": revenue.cumsum() / revenue.sum(),
    })


def revenue_share_of_top_customers(customers, share=0.2):
    curve = revenue_concentration(customers)
    return curve.loc[curve["customer_share"] <= share, "revenue_share"].iloc[-1]
