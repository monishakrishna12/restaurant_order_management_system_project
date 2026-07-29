import sqlite3

conn = sqlite3.connect("restaurant.db")
cursor = conn.cursor()

order_id = int(input("Enter Order ID: "))

print("\nSelect Status")
print("1. Accepted")
print("2. Preparing")
print("3. Ready")
print("4. Delivered")

choice = input("Enter your choice: ")

if choice == "1":
    status = "Accepted"
elif choice == "2":
    status = "Preparing"
elif choice == "3":
    status = "Ready"
elif choice == "4":
    status = "Delivered"
else:
    print("Invalid choice!")
    conn.close()
    exit()

cursor.execute(
    "UPDATE orders SET status=? WHERE id=?",
    (status, order_id)
)

conn.commit()

print("\nStatus updated successfully!")
print("New Status:", status)

conn.close()