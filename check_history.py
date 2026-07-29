import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(order_history)")
columns = cursor.fetchall()

for column in columns:
    print(column)

conn.close()