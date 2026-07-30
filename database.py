import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "restaurant.db")

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # 1. Create Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # 2. Seed default admin user if not exists
    cursor.execute("SELECT id FROM users WHERE username = 'admin1'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin1", "12345"))

    # 3. Create Menu Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT DEFAULT 'Main Course',
            price REAL NOT NULL,
            availability TEXT DEFAULT 'Available'
        )
    """)

    # Seed initial menu items if menu table is empty
    cursor.execute("SELECT COUNT(*) as count FROM menu")
    if cursor.fetchone()["count"] == 0:
        initial_dishes = [
            ("Margherita Pizza", "Main Course", 299.00, "Available"),
            ("Cheese Burger", "Main Course", 180.00, "Available"),
            ("Pasta Alfredo", "Main Course", 240.00, "Available"),
            ("Cold Coffee", "Beverage", 120.00, "Available"),
            ("Chicken Biryani", "Main Course", 340.00, "Available")
        ]
        cursor.executemany("INSERT INTO menu (name, category, price, availability) VALUES (?, ?, ?, ?)", initial_dishes)

    # 4. Create Active Orders Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_number INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    """)

    # 5. Create Order History Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS order_history (
            history_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            table_number INTEGER NOT NULL,
            item_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            total_price REAL NOT NULL,
            status TEXT DEFAULT 'Completed'
        )
    """)

    conn.commit()
    conn.close()
    print("Database tables initialized successfully.")