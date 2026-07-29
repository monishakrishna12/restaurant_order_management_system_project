import sqlite3

conn = sqlite3.connect("restaurant.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL
)
""")

cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Dosa", 50))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Idli", 30))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Vada", 35))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Masala Dosa", 70))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Fried Rice", 100))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Gobi Manchurian", 120))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Veg Biryani", 130))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Chicken Biryani", 180))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Paneer Butter Masala", 160))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Chapati", 25))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Coffee", 25))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Tea", 20))
cursor.execute("INSERT INTO menu (name, price) VALUES (?, ?)", ("Fresh Lime Juice", 50))

conn.commit()
conn.close()

print("Database and menu table created successfully!")