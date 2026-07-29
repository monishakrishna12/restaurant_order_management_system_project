import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

# Delete old orders table
cursor.execute("DROP TABLE IF EXISTS orders")

# Create new orders table with status column
cursor.execute("""
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_number INTEGER,
    item_name TEXT,
    quantity INTEGER,
    total_price REAL,
    status TEXT
)
""")

conn.commit()
conn.close()

print("Orders table recreated successfully!")