import pandas as pd

from src.database import DB_PATH, run_query, save_to_sqlite

NON_PRODUCT_CODES = {
    "POST", "DOT", "M", "m", "C2", "C3", "D", "S", "B",
    "BANK CHARGES", "ADJUST", "ADJUST2", "AMAZONFEE", "CRUK",
    "TEST001", "TEST002",
}


def load_raw(db_path=DB_PATH):
    return run_query("SELECT * FROM raw_transactions", db_path)


def convert_types(transactions):
    converted = transactions.copy()
    converted["invoice_date"] = pd.to_datetime(converted["invoice_date"])
    converted["customer_id"] = converted["customer_id"].astype("Int64")
    converted["description"] = converted["description"].str.strip()
    converted["stock_code"] = converted["stock_code"].str.strip()
    return converted


def is_cancellation(transactions):
    return transactions["invoice"].str.startswith("C")


def is_non_product(transactions):
    codes = transactions["stock_code"]
    return codes.isin(NON_PRODUCT_CODES) | codes.str.lower().str.startswith("gift")


def find_cancelled_sales(sales, cancellations):
    keys = ["customer_id", "stock_code", "quantity"]
    returned = cancellations.dropna(subset=["customer_id"]).assign(quantity=lambda frame: -frame["quantity"])
    candidates = sales.dropna(subset=["customer_id"]).reset_index().rename(columns={"index": "sale_index"})
    matches = pd.merge_asof(
        returned.sort_values("invoice_date")[keys + ["invoice_date"]],
        candidates.sort_values("invoice_date")[keys + ["invoice_date", "sale_index"]],
        on="invoice_date",
        by=keys,
        direction="backward",
    )
    return matches["sale_index"].dropna().astype(int).unique()


def add_revenue(transactions):
    with_revenue = transactions.copy()
    with_revenue["revenue"] = (with_revenue["quantity"] * with_revenue["price"]).round(2)
    return with_revenue


def clean_transactions(raw):
    steps = [("raw rows", len(raw))]

    transactions = convert_types(raw).drop_duplicates()
    steps.append(("after dropping exact duplicates", len(transactions)))

    cancellations = transactions[is_cancellation(transactions)]
    transactions = transactions[~is_cancellation(transactions)]
    steps.append(("after moving cancellations aside", len(transactions)))

    transactions = transactions[~is_non_product(transactions)]
    steps.append(("after dropping postage, fees and adjustments", len(transactions)))

    transactions = transactions[transactions["quantity"] > 0]
    steps.append(("after dropping non-positive quantities", len(transactions)))

    transactions = transactions[transactions["price"] > 0]
    steps.append(("after dropping non-positive prices", len(transactions)))

    cancellations = cancellations[~is_non_product(cancellations)]
    transactions = transactions.drop(index=find_cancelled_sales(transactions, cancellations))
    steps.append(("after dropping sales that were later cancelled", len(transactions)))

    sales = add_revenue(transactions).reset_index(drop=True)
    cancellations = add_revenue(cancellations).reset_index(drop=True)
    report = pd.DataFrame(steps, columns=["step", "rows"])
    report["removed"] = -report["rows"].diff().fillna(0).astype(int)
    return sales, cancellations, report


def build_clean_tables(db_path=DB_PATH):
    sales, cancellations, report = clean_transactions(load_raw(db_path))
    save_to_sqlite(sales, db_path, table="sales")
    save_to_sqlite(cancellations, db_path, table="cancellations")
    print(report.to_string(index=False))
    return sales, cancellations, report


if __name__ == "__main__":
    build_clean_tables()
