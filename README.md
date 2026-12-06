# Group 12 — Retail Store Inventory and Customer Behaviour Analysis System

A simple **four-page** Streamlit application for Python Programming Activity 2. Theme: **cream, beige and brown**. Customer details are entered **only during billing**, then saved in a separate **customers** database table.

## Start in VS Code (Windows)

1. Extract the downloaded ZIP and open the `Retail_Store_Activity2_Minimal_Group12` folder in VS Code.
2. In **Terminal → New Terminal**, run the following commands one at a time:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

If `py` is unavailable, use `python -m venv .venv` for the first command. The site opens at `http://localhost:8501`. Stop it with **Ctrl+C**.

`retail_store.db` is **created automatically at first launch**, in the project folder. Keep the database file if you want to preserve your records. It holds products, suppliers, customers, sales and stock history.

## What changed in this version

- **Billing** accepts multiple products, each with its own quantity.
- Under **Customer details**, choose **New customer** to enter a name plus at least one contact detail (phone/email) **while creating the bill**. Click **Generate bill** once. The customer and the sale are saved together and all purchased product quantities are deducted from stock.
- For a returning customer, choose **Saved customer** and select their existing record. This links the new sale to the same customer (no duplicate profile).
- **Store Records → Customers** is a *view-only list* of customer details; there is **no Add Customer form** there. **Reports → Customers** shows each customer's purchase history and spending.
- If bill creation fails (for example because stock ran out or a phone/email is invalid), **no customer profile or sale is saved**.
- If a phone/email is already registered, select **Saved customer** instead of creating the same person again.

## Four pages, limited to the assignment

| Page | Activity features |
|---|---|
| **Store Records** | Supplier and product records, saved customer records, inventory changes and shortage alerts |
| **Billing** | Enter new customer or select saved customer, multi-product checkout, invoice and automatic stock updates |
| **Reports** | Sales summaries, frequently bought products, customer purchase history, inventory trends, stock alerts and CSV |
| **Public Market Prices** | Retrieve publicly observed product prices with the read-only Open Prices API (internet required) |

## Project files

```text
Retail_Store_Activity2_Minimal_Group12/
├── app.py                 # Streamlit pages and forms
├── operations.py          # Customer-at-billing and multi-product checkout
├── database.py            # SQLite tables
├── validators.py          # Regex for product codes, emails and mobiles
├── analysis.py            # Pandas and NumPy analysis
├── scraper.py             # Public price retrieval
├── requirements.txt       # Streamlit, Pandas, NumPy, Requests, BeautifulSoup
├── README.md              # Setup instructions
├── HOW_TO_USE.md          # Step-by-step demonstrations and expected outcomes
├── .streamlit/
│   └── config.toml        # Beige/brown/cream theme
└── retail_store.db        # Automatically created on first run
```

## Updating an existing project without losing data

If you already have **the previous multi-product version**, stop Streamlit, back up your `retail_store.db`, and replace **only** `app.py` and `operations.py` with the two updated files. Keep the existing `.streamlit/config.toml` and `retail_store.db` unchanged. You can optionally replace the old `README.md` and `HOW_TO_USE.md` with the new guides. Restart Streamlit. Do not copy an empty database over your current database.

If starting fresh, extract the ZIP and run the commands above. The application creates a blank database and a default Walk-in Customer automatically.

## Learning outcomes

- Python **dictionaries** store the cart as `{product_code: quantity}`.
- Python **lists of dictionaries** represent products, customers and other records.
- **SQLite** stores product, supplier, customer, sale and inventory records separately.
- **Regex** validates product codes, supplier details and customer input.
- **Pandas and NumPy** calculate total sales, popular products and customer spending.
- **Requests + Open Prices** retrieve publicly contributed product price observations.

**Notes:** Bills are academic demonstration receipts without GST/tax. Public price observations may be from other countries and different dates, and are not guaranteed live Indian shop prices. The market-price feature requires an internet connection; other pages work offline after package installation.
