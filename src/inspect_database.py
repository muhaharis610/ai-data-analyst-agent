import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "sales.db"

with sqlite3.connect(DB_PATH) as conn:
    tables = [row[0] for row in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )]
    for table in tables:
        columns = conn.execute(f"PRAGMA table_info({table})").fetchall()
        print(f"\n{table}")
        for column in columns:
            print(f"  {column[1]} ({column[2]})")
