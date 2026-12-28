import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "sample_sales.csv"
DB_PATH = BASE_DIR / "data" / "sales.db"

def build_database():
    sales = pd.read_csv(CSV_PATH, parse_dates=["order_date"])
    customers = sales[["customer", "city"]].drop_duplicates().reset_index(drop=True)
    customers.insert(0, "customer_id", range(1, len(customers) + 1))
    products = sales[["product", "category", "unit_price"]].drop_duplicates().reset_index(drop=True)
    products.insert(0, "product_id", range(1, len(products) + 1))
    orders = sales.merge(customers, on=["customer", "city"]).merge(products, on=["product", "category", "unit_price"])
    orders = orders[["order_id", "order_date", "customer_id", "channel", "revenue"]]
    order_items = sales.merge(products, on=["product", "category", "unit_price"])[["order_id", "product_id", "quantity", "unit_price", "revenue"]]
    with sqlite3.connect(DB_PATH) as conn:
        customers.to_sql("customers", conn, if_exists="replace", index=False)
        products.to_sql("products", conn, if_exists="replace", index=False)
        orders.to_sql("orders", conn, if_exists="replace", index=False)
        order_items.to_sql("order_items", conn, if_exists="replace", index=False)
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
        counts = {name: conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0] for (name,) in tables}
    print("Database ready:", DB_PATH)
    print("Tables:", counts)

if __name__ == "__main__":
    build_database()
