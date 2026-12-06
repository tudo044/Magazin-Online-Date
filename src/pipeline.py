from src import analysis, charts
from src.cleaning import build_clean_tables
from src.database import DB_PATH, build_database
from src.download import download_dataset


def build_figures():
    charts.apply_style()
    customers = analysis.customer_summary()
    rfm = analysis.rfm_table(customers)
    return [
        charts.plot_monthly_revenue(analysis.monthly_sales()),
        charts.plot_countries_outside_uk(analysis.country_sales()),
        charts.plot_top_products(analysis.top_products()),
        charts.plot_orders_heatmap(analysis.orders_by_weekday_and_hour()),
        charts.plot_segments(analysis.segment_summary(rfm)),
        charts.plot_revenue_concentration(analysis.revenue_concentration(customers)),
    ]


def print_key_numbers():
    months = analysis.monthly_sales()
    countries = analysis.country_sales()
    customers = analysis.customer_summary()
    orders = analysis.order_values()
    cancellations = analysis.monthly_cancellations()
    total_cancelled = cancellations["cancelled_value"].sum()
    numbers = {
        "net revenue": f"GBP {months['revenue'].sum():,.0f}",
        "orders": f"{len(orders):,}",
        "customers with an ID": f"{len(customers):,}",
        "median order value": f"GBP {orders['order_value'].median():,.2f}",
        "UK share of revenue": f"{countries.iloc[0]['revenue_share']:.1%}",
        "customers with more than one order": f"{(customers['orders'] > 1).mean():.1%}",
        "revenue from top 20% of customers": f"{analysis.revenue_share_of_top_customers(customers):.1%}",
        "cancelled share of ordered value": f"{total_cancelled / (total_cancelled + cancellations['sold_value'].sum()):.1%}",
    }
    for name, value in numbers.items():
        print(f"{name:>36}: {value}")


def run():
    download_dataset()
    if not DB_PATH.exists():
        build_database()
    build_clean_tables()
    for path in build_figures():
        print(f"Saved {path.name}")
    print_key_numbers()


if __name__ == "__main__":
    run()
