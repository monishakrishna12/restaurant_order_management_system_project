import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

cursor.execute("""
INSERT INTO users
(username, password, role)
VALUES (?, ?, ?)
""", ("admin", "admin123", "super_admin"))

conn.commit()
conn.close()

print("Super Admin Added Successfully!")