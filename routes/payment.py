from flask import Blueprint, request, jsonify
from database import get_db_connection

payment = Blueprint("payment", __name__)


# Make Payment
@payment.route("/make_payment", methods=["POST"])
def make_payment():

    data = request.get_json()

    bill_id = data.get("bill_id")
    payment_method = data.get("payment_method")
    amount = data.get("amount")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Check Bill
    cursor.execute(
        "SELECT * FROM bills WHERE id=?",
        (bill_id,)
    )

    bill = cursor.fetchone()

    if not bill:
        conn.close()
        return jsonify({"message": "Bill not found"}), 404

    if amount < bill["grand_total"]:
        conn.close()
        return jsonify({"message": "Insufficient payment"}), 400

    cursor.execute("""
        INSERT INTO payments
        (bill_id, payment_method, payment_status, amount)
        VALUES (?, ?, ?, ?)
    """, (
        bill_id,
        payment_method,
        "Paid",
        amount
    ))

    conn.commit()

    payment_id = cursor.lastrowid

    conn.close()

    return jsonify({
        "message": "Payment Successful",
        "payment_id": payment_id
    })


# View All Payments
@payment.route("/view_payments", methods=["GET"])
def view_payments():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM payments
        ORDER BY id DESC
    """)

    payments = cursor.fetchall()

    conn.close()

    result = []

    for payment in payments:
        result.append(dict(payment))

    return jsonify(result)


# View Single Payment
@payment.route("/view_payment/<int:payment_id>", methods=["GET"])
def view_payment(payment_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM payments WHERE id=?",
        (payment_id,)
    )

    payment = cursor.fetchone()

    conn.close()

    if not payment:
        return jsonify({"message": "Payment not found"}), 404

    return jsonify(dict(payment))