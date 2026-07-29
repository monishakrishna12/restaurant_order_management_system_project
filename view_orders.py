import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

table_number = int(input("Enter table number: "))

cursor.execute("""
SELECT id, item_name, quantity, total_price, status
FROM orders
WHERE table_number = ?
""", (table_number,))

orders = cursor.fetchall()

if orders:
    print("\n------ TABLE", table_number, "ORDER ------")

    grand_total = 0

    for order in orders:
        order_id = order[0]
        item_name = order[1]
        quantity = order[2]
        total_price = order[3]
        status = order[4]

        print("--------------------------------")
        print("Order ID   :", order_id)
        print("Item Name  :", item_name)
        print("Quantity   :", quantity)
        print("Total Price: ₹", total_price)
        print("Status     :", status)

        grand_total += total_price

    print("--------------------------------")
    print("TOTAL BILL : ₹", grand_total)

else:
    print("No orders found for Table", table_number)

conn.close()