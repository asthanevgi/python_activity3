"""Python retail analytics with Pandas and NumPy."""
import numpy as np
import pandas as pd
from database import connect


def read_frame(query):
    with connect() as db:
        return pd.read_sql_query(query, db)


def sales_lines():
    return read_frame("""
        SELECT s.id AS sale_id, s.sold_at, c.id AS customer_id, c.name AS customer,
               p.code AS product_code, p.name AS product, p.category,
               si.quantity, si.unit_price, si.line_total
        FROM sale_items si JOIN sales s ON s.id=si.sale_id
        JOIN customers c ON c.id=s.customer_id
        JOIN products p ON p.code=si.product_code
        ORDER BY s.id DESC
    """)


def inventory():
    return read_frame("""
        SELECT code, name, category, stock_qty, reorder_level, unit_price,
               ROUND(stock_qty*unit_price,2) AS stock_value,
               CASE WHEN stock_qty<=reorder_level THEN 'LOW STOCK' ELSE 'OK' END AS status
        FROM products WHERE active=1 ORDER BY stock_qty, name
    """)


def insights(data):
    if data.empty:
        return {"orders": 0, "units": 0, "revenue": 0.0}
    # NumPy totals; unique orders identified using Pandas.
    return {"orders": int(data["sale_id"].nunique()),
            "units": int(np.sum(data["quantity"].to_numpy())),
            "revenue": float(np.sum(data["line_total"].to_numpy()))}


def top_products(data):
    if data.empty:
        return pd.DataFrame(columns=["product_code", "product", "units_sold", "revenue"])
    return (data.groupby(["product_code", "product"], as_index=False)
            .agg(units_sold=("quantity", "sum"), revenue=("line_total", "sum"))
            .sort_values("units_sold", ascending=False))


def customer_report(data):
    if data.empty:
        return pd.DataFrame(columns=["customer_id", "customer", "orders", "units", "spent"])
    # Group by ID as well as name so different people with the same name stay separate.
    return (data.groupby(["customer_id", "customer"], as_index=False)
            .agg(orders=("sale_id", "nunique"), units=("quantity", "sum"),
                 spent=("line_total", "sum"))
            .sort_values("spent", ascending=False))


def daily_report(data):
    if data.empty:
        return pd.DataFrame(columns=["day", "orders", "revenue"])
    copy = data.copy()
    copy["day"] = pd.to_datetime(copy["sold_at"]).dt.strftime("%Y-%m-%d")
    return (copy.groupby("day", as_index=False)
            .agg(orders=("sale_id", "nunique"), revenue=("line_total", "sum"))
            .sort_values("day"))
