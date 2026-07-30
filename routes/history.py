from flask import Blueprint, jsonify
from database import get_db_connection

history = Blueprint("history", __name__)


# ---------------------------------
# View Complete Order History
# ---------------------------------
@history.route("/order_history", methods=["GET"])
def order_history():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            o.id,
            o.customer_name,
            o.table_number,
            o.restaurant_id,
            o.total_price,
            o.status,
            o.created_at,
            oi.item_name,
            oi.quantity,
            oi.price,
            oi.subtotal
        FROM orders o
        LEFT JOIN order_items oi
        ON o.id = oi.order_id
        ORDER BY o.id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    history_list = []

    for row in rows:
        history_list.append({
            "order_id": row["id"],
            "customer_name": row["customer_name"],
            "table_number": row["table_number"],
            "restaurant_id": row["restaurant_id"],
            "item_name": row["item_name"],
            "quantity": row["quantity"],
            "price": row["price"],
            "subtotal": row["subtotal"],
            "total_price": row["total_price"],
            "status": row["status"],
            "created_at": row["created_at"]
        })

    return jsonify(history_list)


# ---------------------------------
# View History of One Order
# ---------------------------------
@history.route("/order_history/<int:order_id>", methods=["GET"])
def single_order_history(order_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            o.id,
            o.customer_name,
            o.table_number,
            o.restaurant_id,
            o.total_price,
            o.status,
            o.created_at,
            oi.item_name,
            oi.quantity,
            oi.price,
            oi.subtotal
        FROM orders o
        LEFT JOIN order_items oi
        ON o.id = oi.order_id
        WHERE o.id = ?
    """, (order_id,))

    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return jsonify({"message": "Order not found"}), 404

    result = []

    for row in rows:
        result.append({
            "order_id": row["id"],
            "customer_name": row["customer_name"],
            "table_number": row["table_number"],
            "restaurant_id": row["restaurant_id"],
            "item_name": row["item_name"],
            "quantity": row["quantity"],
            "price": row["price"],
            "subtotal": row["subtotal"],
            "total_price": row["total_price"],
            "status": row["status"],
            "created_at": row["created_at"]
        })

    return jsonify(result)