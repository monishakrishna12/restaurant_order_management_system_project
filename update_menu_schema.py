import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

cols = [c[1] for c in cursor.execute("PRAGMA table_info(menu)").fetchall()]
print("Current menu columns:", cols)

if "category" not in cols:
    cursor.execute("ALTER TABLE menu ADD COLUMN category TEXT DEFAULT 'Main Course'")
if "availability" not in cols:
    cursor.execute("ALTER TABLE menu ADD COLUMN availability TEXT DEFAULT 'Available'")

conn.commit()
print("Updated menu columns:", [c[1] for c in cursor.execute("PRAGMA table_info(menu)").fetchall()])
conn.close()
