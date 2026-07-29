import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

table_number = int(input("Enter table number: "))
item_name = input("Enter item name: ")
quantity = int(input("Enter quantity: "))

# Get price automatically from menu table
cursor.execute(
    "SELECT price FROM menu WHERE LOWER(name) = LOWER(?)",
    (item_name,)
)

result = cursor.fetchone()

if result:
    price = result[0]
    total_price = quantity * price

    cursor.execute(
        """INSERT INTO orders
        (table_number, item_name, quantity, total_price, status)
        VALUES (?, ?, ?, ?, ?)""",
        (table_number, item_name, quantity, total_price, "Pending")
    )

    conn.commit()

    print("Order added successfully!")
    print("Table Number:", table_number)
    print("Item:", item_name)
    print("Quantity:", quantity)
    print("Total Price: ₹", total_price)
    print("Status: Pending")

else:
    print("Item not found in menu!")

conn.close()