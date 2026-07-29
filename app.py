import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

DB = "restaurant.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


@app.route('/')
def login():
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')


@app.route('/add_order', methods=['GET', 'POST'])
def add_order():
    message = None
    if request.method == 'POST':
        table_number = request.form.get('table_number')
        item_name = request.form.get('item_name')
        quantity = request.form.get('quantity')

        if not table_number or not item_name or not quantity:
            message = "All fields are required."
        else:
            conn = get_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT price FROM menu WHERE LOWER(name) = LOWER(?)",
                (item_name,)
            )
            result = cursor.fetchone()

            if result:
                price = result['price']
                total_price = int(quantity) * price

                cursor.execute(
                    """INSERT INTO orders (table_number, item_name, quantity, total_price, status)
                       VALUES (?, ?, ?, ?, ?)""",
                    (table_number, item_name, quantity, total_price, "Pending")
                )
                conn.commit()
                conn.close()
                message = f"Order added! {item_name} x{quantity} = ₹{total_price:.2f}"
            else:
                conn.close()
                message = f"Item '{item_name}' not found in menu."

    return render_template('add_order.html', message=message)


@app.route('/view_orders')
def view_orders():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, table_number, item_name, quantity, total_price, status FROM orders"
    )
    orders = cursor.fetchall()
    conn.close()
    return render_template('view_orders.html', orders=orders)


@app.route('/update_status', methods=['GET', 'POST'])
def update_status():
    message = None
    if request.method == 'POST':
        order_id = request.form.get('order_id')
        status = request.form.get('status')

        if not order_id or not status:
            message = "Order ID and status are required."
        else:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (status, order_id)
            )
            if cursor.rowcount == 0:
                message = f"No order found with ID {order_id}."
            else:
                conn.commit()
                message = f"Order #{order_id} status updated to '{status}'."
            conn.close()

    return render_template('update_status.html', message=message)


@app.route('/order_history')
def order_history():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT history_id, order_id, table_number, item_name, quantity, total_price FROM order_history"
    )
    history = cursor.fetchall()
    conn.close()
    return render_template('order_history.html', history=history)


@app.route('/sales_report')
def sales_report():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS cnt FROM order_history")
    total_orders = cursor.fetchone()['cnt']

    cursor.execute("SELECT SUM(total_price) AS total FROM order_history")
    row = cursor.fetchone()
    total_sales = row['total'] if row['total'] else 0.0

    gst = total_sales * 0.05

    cursor.execute("""
        SELECT item_name, COUNT(*) AS cnt
        FROM order_history
        GROUP BY item_name
        ORDER BY cnt DESC
        LIMIT 1
    """)
    top = cursor.fetchone()
    most_ordered = top['item_name'] if top else "No data"

    conn.close()

    return render_template(
        'sales_report.html',
        total_orders=total_orders,
        total_sales=total_sales,
        gst=gst,
        most_ordered=most_ordered
    )


if __name__ == "__main__":
    app.run(debug=True)
