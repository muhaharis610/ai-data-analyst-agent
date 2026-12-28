import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "sales.db"

query = """
SELECT p.product, SUM(oi.revenue) AS total_revenue
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.product
ORDER BY total_revenue DESC
LIMIT 5
"""

with sqlite3.connect(DB_PATH) as conn:
    rows = conn.execute(query).fetchall()

print("Top 5 products by revenue")
for product, revenue in rows:
    print(f"{product}: {revenue}")
