from database import get_db_connection

conn = get_db_connection()
cursor = conn.cursor()

# -------------------------
# Restaurants
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS restaurants(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_name TEXT NOT NULL,
    address TEXT NOT NULL,
    phone TEXT,
    email TEXT
)
""")

# -------------------------
# Users
# Roles: super_admin, admin, waiter, kitchen
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL,
    restaurant_id INTEGER,
    FOREIGN KEY(restaurant_id) REFERENCES restaurants(id)
)
""")

# -------------------------
# Menu
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS menu(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    name TEXT NOT NULL,
    category TEXT,
    price REAL NOT NULL,
    availability TEXT DEFAULT 'Available',
    FOREIGN KEY(restaurant_id) REFERENCES restaurants(id)
)
""")

# -------------------------
# Tables
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS restaurant_tables(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    restaurant_id INTEGER,
    table_number INTEGER,
    status TEXT DEFAULT 'Available',
    FOREIGN KEY(restaurant_id) REFERENCES restaurants(id)
)
""")

# -------------------------
# Orders
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS orders(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    table_number INTEGER,
    restaurant_id INTEGER,
    status TEXT DEFAULT 'Pending',
    total_price REAL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(restaurant_id) REFERENCES restaurants(id)
)
""")

# -------------------------
# Order Items
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS order_items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    menu_id INTEGER,
    item_name TEXT,
    quantity INTEGER,
    price REAL,
    subtotal REAL,
    FOREIGN KEY(order_id) REFERENCES orders(id),
    FOREIGN KEY(menu_id) REFERENCES menu(id)
)
""")

# -------------------------
# Bills
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS bills(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    subtotal REAL,
    tax REAL,
    discount REAL,
    grand_total REAL,
    bill_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(order_id) REFERENCES orders(id)
)
""")

# -------------------------
# Payments
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS payments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bill_id INTEGER,
    payment_method TEXT,
    payment_status TEXT,
    amount REAL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(bill_id) REFERENCES bills(id)
)
""")

# -------------------------
# Order History
# -------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS order_history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    status TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(order_id) REFERENCES orders(id)
)
""")

conn.commit()
conn.close()

print("Database created successfully!")