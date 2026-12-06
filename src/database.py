import sqlite3
from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
EXCEL_PATH = DATA_DIR / "online_retail_II.xlsx"
DB_PATH = DATA_DIR / "retail.db"
SQL_DIR = Path(__file__).resolve().parent.parent / "sql"

COLUMN_NAMES = {
    "Invoice": "invoice",
    "StockCode": "stock_code",
    "Description": "description",
    "Quantity": "quantity",
    "InvoiceDate": "invoice_date",
    "Price": "price",
    "Customer ID": "customer_id",
    "Country": "country",
}


def read_excel(excel_path=EXCEL_PATH):
    sheets = pd.read_excel(excel_path, sheet_name=None, dtype={"Invoice": str, "StockCode": str})
    return pd.concat(sheets.values(), ignore_index=True).rename(columns=COLUMN_NAMES)


def save_to_sqlite(transactions, db_path=DB_PATH, table="raw_transactions"):
    with sqlite3.connect(db_path) as connection:
        transactions.to_sql(table, connection, if_exists="replace", index=False)


def run_query(sql, db_path=DB_PATH):
    with sqlite3.connect(db_path) as connection:
        return pd.read_sql(sql, connection)


def run_sql_file(name, db_path=DB_PATH):
    return run_query((SQL_DIR / name).read_text(), db_path)


def build_database():
    transactions = read_excel()
    save_to_sqlite(transactions)
    print(f"Wrote {len(transactions):,} rows to {DB_PATH}")


if __name__ == "__main__":
    build_database()
