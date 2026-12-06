"""Business operations, including atomic (all-or-nothing) checkout."""
from database import connect, fetch_all, fetch_one
from validators import check_code, check_email, check_name, check_phone


def suppliers():
    return fetch_all("SELECT * FROM suppliers ORDER BY name")


def customers():
    return fetch_all("SELECT * FROM customers ORDER BY id")


def products(active_only=False):
    clause = "WHERE p.active = 1" if active_only else ""
    return fetch_all(f"""
        SELECT p.*, s.name AS supplier_name
        FROM products p JOIN suppliers s ON s.id = p.supplier_id
        {clause} ORDER BY p.name
    """)


def add_supplier(name, email, phone):
    values = (check_name(name, "Supplier name"), check_email(email), check_phone(phone))
    with connect() as db:
        db.execute("INSERT INTO suppliers(name,email,phone) VALUES (?,?,?)", values)


def update_supplier(supplier_id, name, email, phone):
    values = (check_name(name, "Supplier name"), check_email(email),
              check_phone(phone), supplier_id)
    with connect() as db:
        db.execute("UPDATE suppliers SET name=?,email=?,phone=? WHERE id=?", values)


def add_customer(name, email, phone):
    values = (check_name(name, "Customer name"), check_email(email, False),
              check_phone(phone, False))
    if values[1] is None and values[2] is None:
        raise ValueError("Enter at least an email or a mobile number.")
    with connect() as db:
        db.execute("INSERT INTO customers(name,email,phone) VALUES (?,?,?)", values)


def update_customer(customer_id, name, email, phone):
    if customer_id == 1:
        raise ValueError("The default walk-in customer cannot be edited.")
    values = (check_name(name, "Customer name"), check_email(email, False),
              check_phone(phone, False), customer_id)
    if values[1] is None and values[2] is None:
        raise ValueError("Enter at least an email or mobile number.")
    with connect() as db:
        db.execute("UPDATE customers SET name=?,email=?,phone=? WHERE id=?", values)


def add_product(code, name, category, supplier_id, price, stock, reorder):
    code = check_code(code)
    name = check_name(name, "Product name")
    category = check_name(category, "Category")
    if price <= 0 or stock < 0 or reorder < 0:
        raise ValueError("Price must be positive; stock and reorder levels cannot be negative.")
    with connect() as db:
        db.execute("""
            INSERT INTO products
            (code,name,category,supplier_id,unit_price,stock_qty,reorder_level)
            VALUES (?,?,?,?,?,?,?)
        """, (code, name, category, supplier_id, round(price, 2), int(stock), int(reorder)))
        if stock:
            db.execute("""
                INSERT INTO stock_movements(product_code,change_qty,reason)
                VALUES (?,?,?)
            """, (code, int(stock), "Initial stock"))


def edit_product(code, name, category, price, reorder, active):
    name = check_name(name, "Product name")
    category = check_name(category, "Category")
    if price <= 0 or reorder < 0:
        raise ValueError("Invalid price or reorder level.")
    with connect() as db:
        db.execute("""
            UPDATE products SET name=?,category=?,unit_price=?,reorder_level=?,active=?
            WHERE code=?
        """, (name, category, round(price, 2), int(reorder), int(active), code))


def restock_product(code, units):
    if not isinstance(units, int) or units <= 0:
        raise ValueError("Restock units must be a positive whole number.")
    with connect() as db:
        cursor = db.execute("UPDATE products SET stock_qty=stock_qty+? WHERE code=?",
                            (units, code))
        if cursor.rowcount != 1:
            raise ValueError("Product not found.")
        db.execute("""
            INSERT INTO stock_movements(product_code,change_qty,reason)
            VALUES (?,?,'Restock')
        """, (code, units))


def checkout(customer_id, cart, payment_method, new_customer=None):
    """Create one bill, optionally adding its new customer in the same transaction.

    cart is {product_code: positive_integer_quantity}. If new_customer is a
    dict with name/email/phone, customer_id must be None. On a failed bill,
    neither a customer record nor a stock change is saved.
    """
    if not cart:
        raise ValueError("Add products to the cart before billing.")
    if payment_method not in ("Cash", "UPI", "Card"):
        raise ValueError("Unsupported payment method.")
    if any(type(qty) is not int or qty <= 0 for qty in cart.values()):
        raise ValueError("All quantities must be positive whole numbers.")

    customer_values = None
    if new_customer is not None:
        if customer_id is not None:
            raise ValueError("Choose either a new customer or a saved customer.")
        customer_values = (
            check_name(new_customer["name"], "Customer name"),
            check_email(new_customer.get("email", ""), False),
            check_phone(new_customer.get("phone", ""), False),
        )
        if customer_values[1] is None and customer_values[2] is None:
            raise ValueError("Enter a customer email or mobile number.")
    elif customer_id is None:
        raise ValueError("Please select a saved customer or enter a new customer.")

    with connect() as db:
        db.execute("BEGIN IMMEDIATE")  # Prevent concurrent sales from overselling.
        if customer_values is None:
            customer = db.execute("SELECT id FROM customers WHERE id=?", (customer_id,)).fetchone()
            if customer is None:
                raise ValueError("Customer not found.")
        lines = []
        total = 0.0
        for code, qty in cart.items():
            product = db.execute("""
                SELECT code,name,stock_qty,unit_price FROM products
                WHERE code=? AND active=1
            """, (code,)).fetchone()
            if product is None:
                raise ValueError(f"Product {code} is unavailable.")
            if qty > product["stock_qty"]:
                raise ValueError(f"Only {product['stock_qty']} units of {product['name']} remain.")
            price = round(product["unit_price"], 2)
            line_total = round(qty * price, 2)
            total = round(total + line_total, 2)
            lines.append((code, qty, price, line_total))

        if customer_values is not None:
            name, email, phone = customer_values
            # Prevent duplicate customer profiles; reuse via "Saved customer".
            match = db.execute("""
                SELECT id FROM customers
                WHERE (email IS NOT NULL AND email = ?)
                   OR (phone IS NOT NULL AND phone = ?)
                LIMIT 1
            """, (email, phone)).fetchone()
            if match is not None:
                raise ValueError(
                    "This customer email or mobile is already saved. "
                    "Choose 'Saved customer' to generate this bill."
                )
            customer_id = db.execute(
                "INSERT INTO customers(name,email,phone) VALUES (?,?,?)",
                (name, email, phone),
            ).lastrowid

        sale = db.execute("""
            INSERT INTO sales(customer_id,payment_method,total)
            VALUES (?,?,?)
        """, (customer_id, payment_method, total))
        sale_id = sale.lastrowid
        for code, qty, price, line_total in lines:
            update = db.execute("""
                UPDATE products SET stock_qty=stock_qty-?
                WHERE code=? AND active=1 AND stock_qty>=?
            """, (qty, code, qty))
            if update.rowcount != 1:
                raise ValueError(f"Not enough stock for {code}.")
            db.execute("""
                INSERT INTO sale_items(sale_id,product_code,quantity,unit_price,line_total)
                VALUES (?,?,?,?,?)
            """, (sale_id, code, qty, price, line_total))
            db.execute("""
                INSERT INTO stock_movements(product_code,change_qty,reason)
                VALUES (?,?,?)
            """, (code, -qty, f"Sale #{sale_id}"))
    return sale_id


def receipt_text(sale_id):
    sale = fetch_one("""
        SELECT s.*, c.name AS customer_name FROM sales s
        JOIN customers c ON c.id=s.customer_id WHERE s.id=?
    """, (sale_id,))
    if sale is None:
        raise ValueError("Bill not found.")
    items = fetch_all("""
        SELECT p.name, si.quantity, si.unit_price, si.line_total
        FROM sale_items si JOIN products p ON p.code=si.product_code
        WHERE si.sale_id=? ORDER BY si.id
    """, (sale_id,))
    lines = ["RETAIL STORE - TAX-EXCLUSIVE DEMO BILL", "=" * 48,
             f"Invoice: #{sale_id}", f"Date: {sale['sold_at']}",
             f"Customer: {sale['customer_name']}", f"Payment: {sale['payment_method']}",
             "-" * 48]
    for item in items:
        lines.append(f"{item['name']} | {item['quantity']} x Rs.{item['unit_price']:.2f}"
                     f" = Rs.{item['line_total']:.2f}")
    lines.extend(["-" * 48, f"TOTAL: Rs.{sale['total']:.2f}",
                  "Demo invoice: tax/GST not calculated.", "Thank you for shopping!"])
    return "\n".join(lines)


def movements():
    return fetch_all("""
        SELECT recorded_at,product_code,change_qty,reason
        FROM stock_movements ORDER BY id DESC
    """)
