import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM menu")
items = cursor.fetchall()

print("----- RESTAURANT MENU -----")

for item in items:
    print(item)

conn.close()