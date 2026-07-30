from flask import Blueprint, jsonify
from database import get_db_connection

billing = Blueprint("billing", __name__)


# Generate Bill
@billing.route("/generate_bill/<int:order_id>", methods=["GET"])
def generate_bill(order_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    # Get Order
    cursor.execute("""
        SELECT *
        FROM orders
        WHERE id = ?
    """, (order_id,))

    order = cursor.fetchone()

    if not order:
        conn.close()
        return jsonify({"message": "Order not found"}), 404

    subtotal = order["total_price"]

    tax = round(subtotal * 0.05, 2)

    discount = 0

    grand_total = subtotal + tax - discount

    # Save Bill
    cursor.execute("""
        INSERT INTO bills
        (order_id, subtotal, tax, discount, grand_total)
        VALUES (?, ?, ?, ?, ?)
    """, (
        order_id,
        subtotal,
        tax,
        discount,
        grand_total
    ))

    conn.commit()

    bill_id = cursor.lastrowid

    conn.close()

    return jsonify({
        "bill_id": bill_id,
        "order_id": order_id,
        "subtotal": subtotal,
        "tax": tax,
        "discount": discount,
        "grand_total": grand_total
    })


# View Bill
@billing.route("/view_bill/<int:bill_id>", methods=["GET"])
def view_bill(bill_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM bills
        WHERE id = ?
    """, (bill_id,))

    bill = cursor.fetchone()

    conn.close()

    if not bill:
        return jsonify({"message": "Bill not found"}), 404

    return jsonify(dict(bill))


# View All Bills
@billing.route("/view_bills", methods=["GET"])
def view_bills():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM bills
        ORDER BY id DESC
    """)

    bills = cursor.fetchall()

    conn.close()

    result = []

    for bill in bills:
        result.append(dict(bill))

    return jsonify(result)