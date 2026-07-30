from flask import Blueprint, jsonify
from database import get_db_connection

waiter = Blueprint("waiter", __name__)


# View Ready Orders
@waiter.route("/ready_orders", methods=["GET"])
def ready_orders():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM orders
        WHERE status='Ready'
        ORDER BY created_at
    """)

    orders = cursor.fetchall()

    conn.close()

    return jsonify([dict(order) for order in orders])


# Serve Order
@waiter.route("/serve_order/<int:order_id>", methods=["PUT"])
def serve_order(order_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE orders
        SET status='Served'
        WHERE id=?
    """, (order_id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Order Served Successfully"})


# View Served Orders
@waiter.route("/served_orders", methods=["GET"])
def served_orders():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM orders
        WHERE status='Served'
        ORDER BY created_at DESC
    """)

    orders = cursor.fetchall()

    conn.close()

    return jsonify([dict(order) for order in orders])