import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

# Total sales
cursor.execute("SELECT SUM(total_price) FROM order_history")
total_sales = cursor.fetchone()[0]

if total_sales is None:
    total_sales = 0

# Total orders
cursor.execute("SELECT COUNT(*) FROM order_history")
total_orders = cursor.fetchone()[0]

# Most ordered item
cursor.execute("""
SELECT item_name, COUNT(*) AS count
FROM order_history
GROUP BY item_name
ORDER BY count DESC
LIMIT 1
""")

result = cursor.fetchone()

print("\n========== SALES REPORT ==========\n")
print(f"Total Orders : {total_orders}")
print(f"Total Sales  : ₹{total_sales:.2f}")
print(f"GST (5%)     : ₹{total_sales * 0.05:.2f}")

if result:
    print(f"Most Ordered Item : {result[0]} ({result[1]} orders)")
else:
    print("Most Ordered Item : No data")

conn.close()