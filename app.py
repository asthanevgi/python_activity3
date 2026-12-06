"""Group 12 Python Activity 2. Start with: python -m streamlit run app.py"""
import sqlite3

import pandas as pd
import streamlit as st

from database import initialize
from operations import (
    suppliers, customers, products, add_supplier, update_supplier,
    add_product, edit_product,
    restock_product, checkout, receipt_text, movements,
)
from analysis import sales_lines, inventory, insights, top_products, customer_report, daily_report
from scraper import fetch_market_prices

st.set_page_config(page_title="Retail Store | Group 12", page_icon="🛒", layout="centered")
initialize()  # Automatically creates retail_store.db on the first run.

st.markdown("""
<style>
    .block-container {max-width: 900px; padding-top: 1.3rem;}
    h1, h2, h3 {color: #62402B !important;}
    [data-testid="stSidebar"] {border-right: 1px solid #DCC7AE;}
    [data-testid="stMetric"] {
        background: #F2E5D3; padding: 0.85rem;
        border: 1px solid #DDC6A8; border-radius: 9px;
    }
    div.stButton > button[kind="primary"],
    div.stFormSubmitButton > button[kind="primary"] {
        background-color: #765138; color: white; border-color: #765138;
    }
</style>
""", unsafe_allow_html=True)

if "bill_selection_version" not in st.session_state:
    st.session_state.bill_selection_version = 0
if "last_bill" not in st.session_state:
    st.session_state.last_bill = None
if "notice" in st.session_state:
    st.success(st.session_state.pop("notice"))


def save(action, *args, message="Saved successfully."):
    """Run a database operation with friendly input-error messages."""
    try:
        action(*args)
        st.session_state.notice = message
        st.rerun()
    except (ValueError, sqlite3.IntegrityError) as exc:
        st.error(f"Could not save: {exc}")


def show_table(data, columns=None):
    frame = data.copy() if isinstance(data, pd.DataFrame) else pd.DataFrame(data)
    if frame.empty:
        st.info("No records yet.")
    else:
        if columns:
            frame = frame[columns]
        st.dataframe(frame, hide_index=True, use_container_width=True)
    return frame


def export_csv(frame, filename):
    st.download_button("Download report (CSV)", frame.to_csv(index=False).encode("utf-8"),
                       file_name=filename, mime="text/csv")


st.sidebar.title("Retail Store")
page = st.sidebar.radio("Choose a page", ["Store Records", "Billing", "Reports", "Product Prices"])

if page == "Store Records":
    st.title("Store Records")
    st.caption("Manage suppliers, products, customers and product stock.")
    supplier_tab, product_tab, customer_tab = st.tabs(["Suppliers", "Products & Stock", "Customers"])

    with supplier_tab:
        st.subheader("Suppliers")
        supp = suppliers()
        show_table(supp, ["id", "name", "email", "phone"])
        with st.form("new_supplier", clear_on_submit=True):
            st.markdown("**Add supplier**")
            name = st.text_input("Supplier name")
            email = st.text_input("Supplier email")
            phone = st.text_input("Supplier phone (Indian mobile)")
            submitted = st.form_submit_button("Save supplier", type="primary")
        if submitted:
            save(add_supplier, name, email, phone, message="Supplier added.")
        if supp:
            with st.expander("Edit supplier"):
                lookup = {s["id"]: s for s in supp}
                sid = st.selectbox("Select supplier", list(lookup),
                                   format_func=lambda key: lookup[key]["name"])
                current = lookup[sid]
                with st.form(f"edit_supplier_{sid}"):
                    name = st.text_input("Name", value=current["name"])
                    email = st.text_input("Email", value=current["email"])
                    phone = st.text_input("Phone", value=current["phone"])
                    submitted = st.form_submit_button("Update supplier")
                if submitted:
                    save(update_supplier, sid, name, email, phone, message="Supplier updated.")

    with product_tab:
        st.subheader("Products and Stock")
        all_products = products()
        show_table(all_products, ["code", "name", "category", "supplier_name",
                                  "unit_price", "stock_qty", "reorder_level"])
        stocks = inventory()
        low = stocks[stocks["status"] == "LOW STOCK"] if not stocks.empty else stocks
        if not low.empty:
            st.warning(f"Low-stock alert: {len(low)} product(s) need restocking.")
            show_table(low, ["code", "name", "stock_qty", "reorder_level"])

        with st.expander("Add product", expanded=not bool(all_products)):
            supp = suppliers()
            if not supp:
                st.info("First add a supplier in the Suppliers tab.")
            else:
                names = {s["id"]: s["name"] for s in supp}
                with st.form("new_product", clear_on_submit=True):
                    code = st.text_input("Product code (example: GROC-1001)")
                    name = st.text_input("Product name")
                    category = st.text_input("Category", value="Groceries")
                    sid = st.selectbox("Supplier", list(names), format_func=lambda key: names[key])
                    price = st.number_input("Price (₹)", min_value=0.01, value=50.0, step=1.0)
                    qty = st.number_input("Opening stock", min_value=0, value=10, step=1)
                    level = st.number_input("Alert when stock reaches", min_value=0, value=5, step=1)
                    submitted = st.form_submit_button("Save product", type="primary")
                if submitted:
                    save(add_product, code, name, category, sid, price, int(qty), int(level),
                         message="Product added. Stock is recorded.")

        if all_products:
            lookup = {p["code"]: p for p in all_products}
            with st.expander("Update product"):
                code = st.selectbox("Select product", list(lookup),
                                    format_func=lambda key: f"{lookup[key]['name']} ({key})", key="product_edit")
                current = lookup[code]
                with st.form(f"update_product_{code}"):
                    name = st.text_input("Name", value=current["name"])
                    category = st.text_input("Category", value=current["category"])
                    price = st.number_input("Price (₹)", min_value=0.01,
                                            value=float(current["unit_price"]))
                    level = st.number_input("Low-stock alert level", min_value=0,
                                            value=int(current["reorder_level"]), step=1)
                    available = st.checkbox("Available for billing", value=bool(current["active"]))
                    submitted = st.form_submit_button("Update product")
                if submitted:
                    save(edit_product, code, name, category, price, int(level), available,
                         message="Product updated.")

            with st.expander("Add stock (restock)"):
                with st.form("restock"):
                    code = st.selectbox("Select product", list(lookup),
                                        format_func=lambda key: f"{lookup[key]['name']} ({key})")
                    quantity = st.number_input("Units to add", min_value=1, value=5, step=1)
                    submitted = st.form_submit_button("Update stock", type="primary")
                if submitted:
                    save(restock_product, code, int(quantity), message="Stock increased and recorded.")

    with customer_tab:
        st.subheader("Saved customers")
        st.caption("Customers are added only when you generate a bill. Their details are stored separately here.")
        show_table(customers(), ["id", "name", "email", "phone"])
        st.info("To add a new customer, open Billing and enter their details when creating an order.")

elif page == "Billing":
    st.title("Billing")
    st.caption("Select one or more products, set their quantities, and generate one bill.")

    sellable = [p for p in products(True) if p["stock_qty"] > 0]
    catalog = {p["code"]: p for p in sellable}

    if not catalog:
        st.info("Add a product with stock in Store Records to start billing.")
    else:
        # A multiselect lets the user choose several products in a single order.
        # Changing the version after checkout resets the selection for the next bill.
        version = st.session_state.bill_selection_version
        chosen_codes = st.multiselect(
            "Select products (you can select more than one)",
            options=list(catalog),
            format_func=lambda code: f"{catalog[code]['name']} — ₹{catalog[code]['unit_price']:.2f} ({catalog[code]['stock_qty']} left)",
            key=f"bill_products_{version}",
            placeholder="Choose products for this bill",
        )

        if chosen_codes:
            cart = {}  # Python dictionary: {product_code: quantity}
            bill_rows = []
            for code in chosen_codes:
                product = catalog[code]
                qty = st.number_input(
                    f"Quantity — {product['name']} ({code})",
                    min_value=1,
                    max_value=int(product["stock_qty"]),
                    value=1,
                    step=1,
                    key=f"bill_qty_{version}_{code}",
                )
                cart[code] = int(qty)
                bill_rows.append({
                    "Product": product["name"],
                    "Qty": int(qty),
                    "Price (₹)": float(product["unit_price"]),
                    "Amount (₹)": round(int(qty) * float(product["unit_price"]), 2),
                })

            st.subheader("Bill summary")
            show_table(bill_rows)
            total = round(sum(row["Amount (₹)"] for row in bill_rows), 2)
            st.write(f"**Total: ₹{total:,.2f}**")

            st.subheader("Customer details")
            customer_type = st.radio(
                "Customer for this bill", ["New customer", "Saved customer"],
                horizontal=True, key=f"bill_customer_type_{version}",
            )
            customer_id = None
            new_customer = None
            if customer_type == "New customer":
                name = st.text_input("Customer name", key=f"bill_customer_name_{version}")
                phone = st.text_input("Customer mobile (optional)", key=f"bill_customer_phone_{version}")
                email = st.text_input("Customer email (optional)", key=f"bill_customer_email_{version}")
                st.caption("Enter a name and at least one contact detail (mobile or email). "
                           "The customer is saved only if the bill is generated successfully.")
                new_customer = {"name": name, "phone": phone, "email": email}
            else:
                buyer_map = {c["id"]: c["name"] for c in customers()}
                customer_id = st.selectbox(
                    "Select a saved customer", list(buyer_map),
                    format_func=lambda key: f"{buyer_map[key]} (ID {key})",
                    key=f"bill_existing_customer_{version}",
                )
            payment = st.selectbox("Payment", ["Cash", "UPI", "Card"],
                                   key=f"bill_payment_{version}")
            if st.button("Generate bill", type="primary"):
                try:
                    sale_id = checkout(customer_id, cart, payment, new_customer=new_customer)
                    st.session_state.last_bill = sale_id
                    st.session_state.bill_selection_version += 1
                    st.session_state.notice = (
                        f"Bill #{sale_id} saved. Customer and stock records updated."
                    )
                    st.rerun()
                except (ValueError, sqlite3.IntegrityError) as exc:
                    st.error(f"Could not generate bill: {exc}")
        else:
            st.info("Choose the products you want to include in one bill.")

    if st.session_state.last_bill:
        st.subheader("Generated bill")
        bill_id = st.session_state.last_bill
        bill_text = receipt_text(bill_id)
        st.code(bill_text, language="text")
        st.download_button("Download bill", bill_text, file_name=f"bill_{bill_id}.txt",
                           mime="text/plain")
    st.caption("Academic bill: GST/taxes are not calculated.")

elif page == "Reports":
    st.title("Reports")
    sale_data = sales_lines()
    metrics = insights(sale_data)  # Uses NumPy; reports use Pandas.
    a, b, c = st.columns(3)
    a.metric("Orders", metrics["orders"])
    b.metric("Units sold", metrics["units"])
    c.metric("Sales (₹)", f"{metrics['revenue']:,.2f}")
    sales_tab, customer_tab, stock_tab = st.tabs(["Sales", "Customers", "Stock"])

    with sales_tab:
        st.subheader("Sales records")
        show_table(sale_data, ["sale_id", "sold_at", "customer", "product", "quantity", "line_total"])
        export_csv(sale_data, "sales_summary.csv")
        best = top_products(sale_data)
        st.subheader("Frequently purchased products")
        show_table(best, ["product_code", "product", "units_sold", "revenue"])
        if not best.empty:
            st.bar_chart(best.set_index("product_code")["units_sold"])
        trends = daily_report(sale_data)
        st.subheader("Sales trend by date")
        if trends.empty:
            st.caption("Make a sale to see the sales trend.")
        else:
            st.line_chart(trends.set_index("day")["revenue"])
        if not sale_data.empty:
            bill_id = st.selectbox("View an existing bill", sorted(sale_data["sale_id"].unique(), reverse=True))
            st.download_button("Download selected bill", receipt_text(int(bill_id)),
                               file_name=f"bill_{int(bill_id)}.txt", mime="text/plain")

    with customer_tab:
        st.subheader("Customer purchase report")
        customer_data = customer_report(sale_data)
        show_table(customer_data, ["customer_id", "customer", "orders", "units", "spent"])
        export_csv(customer_data, "customer_purchase_report.csv")
        if not sale_data.empty:
            available_customers = {c["id"]: c["name"] for c in customers()}
            ids = sorted(sale_data["customer_id"].unique().tolist())
            selected = st.selectbox("View purchase history", ids,
                                    format_func=lambda key: f"{available_customers.get(int(key), 'Customer')} (ID {key})")
            history = sale_data[sale_data["customer_id"] == selected]
            show_table(history, ["sale_id", "sold_at", "product", "quantity", "line_total"])

    with stock_tab:
        st.subheader("Stock report and alerts")
        stock = inventory()
        show_table(stock, ["code", "name", "stock_qty", "reorder_level", "stock_value", "status"])
        export_csv(stock, "stock_report.csv")
        low = stock[stock["status"] == "LOW STOCK"] if not stock.empty else stock
        if not low.empty:
            st.warning(f"{len(low)} product(s) have low stock.")
        st.subheader("Inventory trend")
        history = pd.DataFrame(movements())
        if history.empty:
            st.caption("Add a product and restock or sell it to see inventory changes.")
        else:
            selected_code = st.selectbox("Product", sorted(history["product_code"].unique()))
            series = history[history["product_code"] == selected_code].iloc[::-1].copy()
            series["Stock remaining"] = series["change_qty"].cumsum()
            series["Update"] = range(1, len(series) + 1)
            st.line_chart(series.set_index("Update")["Stock remaining"])

else:
    st.title("Public Market Prices")
    st.write("Retrieve publicly available product names and observed prices from "
             "[Open Prices (Open Food Facts)](https://prices.openfoodfacts.org/).")
    st.caption("Prices are crowdsourced observations, shown in their original currencies and dates. "
               "They may be from outside India and are not guaranteed current shop prices. Internet required.")
    if st.button("Fetch public prices", type="primary"):
        try:
            st.session_state.prices = fetch_market_prices()
            st.success(f"Retrieved {len(st.session_state.prices)} public price records.")
        except Exception as exc:
            st.error(f"Could not retrieve public prices. Check your internet connection or try later: {exc}")
    if st.session_state.get("prices"):
        frame = pd.DataFrame(st.session_state.prices)
        show_table(frame)
        export_csv(frame, "public_market_prices.csv")
    st.caption("Data attribution: Open Prices contributors • Open Database License (ODbL).")
