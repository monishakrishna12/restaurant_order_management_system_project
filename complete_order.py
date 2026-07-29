import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

table_number = int(input("Enter table number to complete payment: "))

cursor.execute(
    "SELECT id, item_name, quantity, total_price FROM orders WHERE table_number = ?",
    (table_number,)
)

orders = cursor.fetchall()

if len(orders) == 0:
    print("No active order found for Table", table_number)

else:
    total_bill = 0

    print("\n------ BILL ------")

    for order in orders:
        order_id, item_name, quantity, total_price = order

        print(f"{item_name} x {quantity} = ₹{total_price}")

        total_bill += total_price

        # Save order to history
        cursor.execute("""
            INSERT INTO order_history
            (order_id, table_number, item_name, quantity, total_price)
            VALUES (?, ?, ?, ?, ?)
        """, (order_id, table_number, item_name, quantity, total_price))

    # GST Calculation (5%)
    gst = total_bill * 0.05
    final_bill = total_bill + gst

    print("-----------------------------")
    print(f"Food Total : ₹{total_bill:.2f}")
    print(f"GST (5%)   : ₹{gst:.2f}")
    print("-----------------------------")
    print(f"Final Bill : ₹{final_bill:.2f}")

    # Delete completed orders
    cursor.execute(
        "DELETE FROM orders WHERE table_number = ?",
        (table_number,)
    )

    conn.commit()

    print("\nPayment completed successfully!")
    print("Order saved in history!")
    print(f"Table {table_number} is now available.")

conn.close()