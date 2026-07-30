from flask import Blueprint, request, jsonify
from database import get_db_connection

orders = Blueprint("orders", __name__)


# -----------------------------
# Place Order
# -----------------------------
@orders.route("/place_order", methods=["POST"])
def place_order():

    data = request.get_json()

    customer_name = data.get("customer_name")
    table_number = data.get("table_number")
    restaurant_id = data.get("restaurant_id")
    menu_id = data.get("menu_id")
    quantity = data.get("quantity")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get menu item
    cursor.execute(
        "SELECT * FROM menu WHERE id=?",
        (menu_id,)
    )

    menu = cursor.fetchone()

    if not menu:
        conn.close()
        return jsonify({"message": "Menu item not found"}), 404

    total_price = menu["price"] * quantity

    # Create Order
    cursor.execute("""
        INSERT INTO orders
        (customer_name, table_number, restaurant_id, total_price, status)
        VALUES (?, ?, ?, ?, ?)
    """, (
        customer_name,
        table_number,
        restaurant_id,
        total_price,
        "Pending"
    ))

    order_id = cursor.lastrowid

    # Save Order Item
    cursor.execute("""
        INSERT INTO order_items
        (order_id, menu_id, item_name, quantity, price, subtotal)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        order_id,
        menu_id,
        menu["name"],
        quantity,
        menu["price"],
        total_price
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Order placed successfully",
        "order_id": order_id,
        "total_price": total_price
    }), 201


# -----------------------------
# View Orders
# -----------------------------
@orders.route("/view_orders", methods=["GET"])
def view_orders():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM orders ORDER BY id DESC")

    orders_list = cursor.fetchall()

    conn.close()

    result = []

    for order in orders_list:
        result.append({
            "id": order["id"],
            "customer_name": order["customer_name"],
            "table_number": order["table_number"],
            "restaurant_id": order["restaurant_id"],
            "total_price": order["total_price"],
            "status": order["status"],
            "created_at": order["created_at"]
        })

    return jsonify(result)


# -----------------------------
# View Single Order
# -----------------------------
@orders.route("/view_order/<int:order_id>", methods=["GET"])
def view_order(order_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM orders WHERE id=?",
        (order_id,)
    )

    order = cursor.fetchone()

    conn.close()

    if not order:
        return jsonify({"message": "Order not found"}), 404

    return jsonify(dict(order))


# -----------------------------
# Update Order Status
# -----------------------------
@orders.route("/update_order_status/<int:order_id>", methods=["PUT"])
def update_order_status(order_id):

    data = request.get_json()

    status = data.get("status")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE orders
        SET status=?
        WHERE id=?
    """, (
        status,
        order_id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Order status updated successfully"})


# -----------------------------
# Delete Order
# -----------------------------
@orders.route("/delete_order/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM order_items WHERE order_id=?",
        (order_id,)
    )

    cursor.execute(
        "DELETE FROM orders WHERE id=?",
        (order_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({"message": "Order deleted successfully"})