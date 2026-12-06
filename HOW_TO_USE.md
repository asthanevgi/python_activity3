# HOW TO USE — Group 12 Python Activity 2

## Retail Store Inventory and Customer Behaviour Analysis System

**Pages:** Store Records, Billing, Reports, Public Market Prices. **Theme:** beige, brown and cream. No separate Add Customer form: customer details are entered when generating a bill, and stored separately in the `customers` table.

## Setup (VS Code)

Extract the ZIP, open the project folder in VS Code, choose **Terminal → New Terminal**, and run:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open `http://localhost:8501`. The `retail_store.db` file appears automatically in this folder on first run. No manual SQLite installation is required.

## Task 1 — Add a supplier

**Where:** Store Records → Suppliers.

Enter **Fresh Supply Distributors**, email `supplier@example.com`, and phone `9876543210`. Click **Save supplier**.

**What is achieved:** A new supplier is stored with an ID and shown in the table. The email and phone are checked by regex. Invalid formats are rejected. You can use **Edit supplier** to correct an existing supplier.

## Task 2 — Add products and starting stock

**Where:** Store Records → Products & Stock → Add product.

| Field | Product 1 | Product 2 |
|---|---|---|
| Product code | `GROC-1001` | `DAIR-1002` |
| Product name | Rice 1 kg | Milk 1 L |
| Category | Groceries | Dairy |
| Supplier | Fresh Supply Distributors | Fresh Supply Distributors |
| Price | ₹65 | ₹58 |
| Opening stock | 10 | 6 |
| Low-stock alert level | 5 | 2 |

Add both products separately using **Save product**.

**What is achieved:** Products and their stock quantities are stored. Product code is validated with regex. Opening stock is recorded in stock history. You can later edit a product or use **Add stock (restock)** to increase quantity.

## Task 3 — Create ONE bill with multiple products and a NEW customer

**Where:** Billing.

1. Click **Select products (you can select more than one)** and choose **Rice 1 kg** and **Milk 1 L**.
2. Set the Rice quantity to **6** and Milk quantity to **1**.
3. Verify the bill summary: Rice `6 × ₹65 = ₹390`, Milk `1 × ₹58 = ₹58`, total **₹448**.
4. Under **Customer details**, select **New customer** (the default).
5. Enter customer name **Ananya Rao**, mobile `9876543212`, and email `ananya@example.com`. At least one valid contact detail must be provided, so email can be left blank if the mobile is valid, or vice versa.
6. Choose payment **UPI** and click **Generate bill**.
7. Click **Download bill** to save the receipt.

**What is achieved:** One invoice is generated for two products. Ananya's contact details are **saved separately in the customers table**, while the bill is saved in **sales** and each purchased item in **sale_items**. Rice stock goes from **10 to 4**, and Milk stock from **6 to 5**. A **low-stock alert** appears for Rice because 4 is less than its reorder level of 5.

**Important:** Ananya is added **only when the bill succeeds**, not just when you type into the form. A failed checkout does not save a new customer, sale or stock deduction.

## Task 4 — View saved customer details separately

**Where:** Store Records → Customers.

Open the **Customers** tab. Find Ananya Rao's name, email and mobile, along with her customer ID. There is intentionally **no Add Customer button** here.

**What is achieved:** Demonstrates that customer contact details are maintained in a **separate database table** even though they were collected during billing.

## Task 5 — Bill a returning customer without adding them again

**Where:** Billing.

1. Select one or more products and their quantities.
2. Under **Customer details**, choose **Saved customer**.
3. Select **Ananya Rao** by name and ID.
4. Choose payment method and click **Generate bill**.

**What is achieved:** The new sale is linked to Ananya's existing customer ID, not a duplicate new record. Both purchases can then be viewed in her purchase history.

**If you type a phone or email already stored for another customer in New customer mode:** The app asks you to use **Saved customer** instead.

## Task 6 — Check low-stock alerts and update inventory

**Where:** Store Records → Products & Stock.

After Task 3, Rice has **4** units remaining; its warning level is **5**, so the website displays a low-stock warning.

1. Expand **Add stock (restock)**.
2. Select Rice 1 kg and enter **10** units.
3. Click **Update stock**.

**What is achieved:** Rice stock becomes **14**, its alert clears, and a restock movement is saved. Inventory changes are traceable as opening stock → purchase → restock.

## Task 7 — Analyse sales and frequently purchased products

**Where:** Reports → Sales.

Check the summary cards (orders, units sold and revenue), **Sales records**, **Frequently purchased products**, and the **Sales trend by date** chart. Optionally download the CSV or an earlier receipt.

**What is achieved:** Pandas groups sales lines by product; NumPy helps calculate totals. Frequently purchased products and sales summaries are displayed.

## Task 8 — Analyse customer behaviour

**Where:** Reports → Customers.

Look at each saved customer's **orders, units purchased and total spent**. Choose **Ananya Rao** under **View purchase history** to see her past purchases. Download the customer report if needed.

**What is achieved:** Each customer's spending and purchasing frequency are calculated from sales linked to their saved customer ID.

## Task 9 — Monitor inventory trends

**Where:** Reports → Stock.

View the product stock table and low-stock statuses. Under **Inventory trend**, choose Rice. The chart shows the stock movement from initial stock to sales deduction and restocking. Download the stock CSV if needed.

**What is achieved:** A stock trend and stock alert report are generated from recorded stock movements.

## Task 10 — Extract public product information and prices

**Where:** Public Market Prices.

Connect to the internet, click **Fetch public prices**, view product/barcode/price/currency/observation-date fields, then optionally download the CSV.

**What is achieved:** The app uses Python Requests with the permitted, read-only **Open Prices** public API, and displays publicly contributed product price observations. These are **not guaranteed current or Indian market prices**; check the currency and observation date. External API availability cannot be guaranteed.

## Task 11 — Demonstrate regex validation

Try these invalid inputs when creating a supplier, product or new customer on the Billing page:

| Field | Invalid example | Valid example |
|---|---|---|
| Product code | `GROC_1001` | `GROC-1001` |
| Supplier/customer email | `abc@@gmail` | `abc@gmail.com` |
| Indian mobile | `12345` | `9876543210` |

**What is achieved:** Incorrect inputs show validation errors and are not saved. A new customer requires a valid name and either a valid mobile or valid email.

## Assignment coverage

| Requirement | Feature / proof |
|---|---|
| Maintain product, supplier, customer and sales records | Store Records tables, Billing sales, SQLite database |
| Inventory and stock updates | Product restock, automatic bill deductions |
| Customer orders and bills | Multi-product Billing, downloadable invoice |
| Data structures | Dictionaries for cart, lists of dictionaries for records, database tables |
| Pandas and NumPy analysis | Reports → Sales, Customers, Stock |
| Public product information and prices | Public Market Prices (permitted read-only API) |
| Regex validation | Product codes, supplier details, billing customer details |
| Stock alerts, sales summaries and customer reports | Reports and Products & Stock |

**Academic note:** The invoice is a teaching example and excludes GST/tax calculation. No external website may guarantee price freshness or availability.
