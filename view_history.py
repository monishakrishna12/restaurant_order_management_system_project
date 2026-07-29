import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM order_history")
history = cursor.fetchall()

if len(history) == 0:
    print("No order history found!")

else:
    print("\n========== ORDER HISTORY ==========\n")

    for row in history:
        print(f"History ID   : {row[0]}")
        print(f"Order ID     : {row[1]}")
        print(f"Table Number : {row[2]}")
        print(f"Item Name    : {row[3]}")
        print(f"Quantity     : {row[4]}")
        print(f"Total Price  : ₹{row[5]}")
        print("-----------------------------------")

conn.close()