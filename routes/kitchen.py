from flask import Blueprint, request, jsonify
from database import get_db_connection

kitchen = Blueprint("kitchen", __name__)


# View Pending Orders
@kitchen.route("/pending_orders", methods=["GET"])
def pending_orders():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM orders
        WHERE status='Pending'
        ORDER BY created_at
    """)

    orders = cursor.fetchall()
    conn.close()

    result = []

    for order in orders:
        result.append(dict(order))

    return jsonify(result)


# View Preparing Orders
@kitchen.route("/preparing_orders", methods=["GET"])
def preparing_orders():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM orders
        WHERE status='Preparing'
    """)

    orders = cursor.fetchall()
    conn.close()

    return jsonify([dict(order) for order in orders])


# Mark Order as Preparing
@kitchen.route("/start_preparing/<int:order_id>", methods=["PUT"])
def start_preparing(order_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE orders
        SET status='Preparing'
        WHERE id=?
    """, (order_id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Order is now Preparing"})


# Mark Order as Ready
@kitchen.route("/order_ready/<int:order_id>", methods=["PUT"])
def order_ready(order_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE orders
        SET status='Ready'
        WHERE id=?
    """, (order_id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Order is Ready"})