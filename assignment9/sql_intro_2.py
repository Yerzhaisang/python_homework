import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

ASSIGNMENT_DIR = Path(__file__).resolve().parent
DB_PATH = ASSIGNMENT_DIR.parent / "db" / "lesson.db"


# Task 5: Join orders with product data and summarize by product.
def main():
    try:
        with closing(sqlite3.connect(f"{DB_PATH.as_uri()}?mode=ro", uri=True)) as conn:
            df = pd.read_sql_query("""
                SELECT line_items.line_item_id, line_items.quantity,
                       products.product_id, products.product_name, products.price
                FROM line_items
                JOIN products ON line_items.product_id = products.product_id
            """, conn)
    except (sqlite3.Error, pd.errors.DatabaseError) as error:
        raise SystemExit(f"Could not read {DB_PATH}: {error}") from error

    print(df.head())

    df["total"] = df["quantity"] * df["price"]
    print(df.head())

    summary = df.groupby("product_id").agg({
        "line_item_id": "count",
        "total": "sum",
        "product_name": "first",
    })
    print(summary.head())

    summary = summary.sort_values("product_name")
    summary.to_csv(ASSIGNMENT_DIR / "order_summary.csv")


if __name__ == "__main__":
    main()
