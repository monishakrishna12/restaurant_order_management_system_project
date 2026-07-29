import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

# Delete old history table
cursor.execute("DROP TABLE IF EXISTS order_history")

# Create new history table
cursor.execute("""
CREATE TABLE order_history (
    history_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER,
    table_number INTEGER,
    item_name TEXT,
    quantity INTEGER,
    total_price REAL
)
""")

conn.commit()
conn.close()

print("Order history table recreated successfully!")