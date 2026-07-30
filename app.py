from flask import Flask, jsonify, render_template, request, redirect, url_for
from dotenv import load_dotenv
import os
import bcrypt
from database import get_db_connection, init_db

from routes.auth import auth
from routes.admin import admin
from routes.menu import menu
from routes.orders import orders
from routes.history import history
from routes.billing import billing
from routes.payment import payment
from routes.tables import tables
from routes.kitchen import kitchen
from routes.waiters import waiter
from routes.dashboard import dashboard

# Load environment variables
load_dotenv()


def create_app():
    init_db()
    base_dir = os.path.dirname(os.path.abspath(__file__))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "templates"),
        static_folder=os.path.join(base_dir, "static")
    )

    # Secret Key
    app.config["SECRET_KEY"] = os.getenv(
        "SECRET_KEY",
        "restaurant_secret_key"
    )

    # -----------------------------
    # Home Page
    # -----------------------------
    @app.route("/")
    @app.route("/home")
    def home():
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) AS total FROM menu")
        res_menu = cursor.fetchone()
        total_menu_items = res_menu["total"] if res_menu else 0

        cursor.execute("SELECT COUNT(*) AS total FROM orders")
        res_orders = cursor.fetchone()
        active_orders = res_orders["total"] if res_orders else 0

        cursor.execute("SELECT IFNULL(SUM(total_price), 0) AS total FROM order_history")
        res_rev = cursor.fetchone()
        total_revenue = res_rev["total"] if res_rev else 0.0

        conn.close()

        return render_template(
            "home.html",
            total_menu_items=total_menu_items,
            active_orders=active_orders,
            total_revenue=total_revenue
        )

    # -----------------------------
    # Authentication & Dashboard
    # -----------------------------
    @app.route("/login", methods=["GET", "POST"])
    def login_page():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "").strip()

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()
            conn.close()

            if user:
                stored_pwd = user["password"]
                valid = False
                if stored_pwd == password:
                    valid = True
                else:
                    try:
                        if bcrypt.checkpw(password.encode("utf-8"), stored_pwd.encode("utf-8")):
                            valid = True
                    except Exception:
                        pass
                if valid:
                    return redirect(url_for("dashboard_page"))

            return render_template("login.html", error="Invalid Username or Password")

        return render_template("login.html")

    @app.route("/dashboard")
    def dashboard_page():
        return render_template("dashboard.html")

    # -----------------------------
    # Menu Management
    # -----------------------------
    @app.route("/manage_menu", methods=["GET", "POST"])
    def manage_menu_page():
        message = None
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "Main Course").strip()
            price = request.form.get("price")
            availability = request.form.get("availability", "Available").strip()

            if not name or not price:
                message = "Dish Name and Price are required!"
            else:
                try:
                    price_val = float(price)
                    conn = get_db_connection()
                    cursor = conn.cursor()

                    cursor.execute("SELECT id FROM menu WHERE LOWER(name) = LOWER(?)", (name,))
                    if cursor.fetchone():
                        message = f"Dish '{name}' already exists in the menu!"
                    else:
                        cursor.execute("""
                            INSERT INTO menu (name, category, price, availability)
                            VALUES (?, ?, ?, ?)
                        """, (name, category, price_val, availability))
                        conn.commit()
                        message = f"Dish '{name}' added to menu successfully!"
                    conn.close()
                except Exception as e:
                    message = f"Error adding dish: {str(e)}"

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM menu ORDER BY name")
        menu_items = cursor.fetchall()
        conn.close()

        return render_template("manage_menu.html", message=message, menu_items=menu_items)

    @app.route("/delete_menu_item/<int:item_id>", methods=["POST", "GET"])
    def delete_menu_item_page(item_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM menu WHERE id = ?", (item_id,))
        conn.commit()
        conn.close()
        return redirect(url_for("manage_menu_page"))

    # -----------------------------
    # Order Operations
    # -----------------------------
    @app.route("/add_order", methods=["GET", "POST"])
    def add_order_page():
        message = None
        if request.method == "POST":
            table_number = request.form.get("table_number")
            item_name = request.form.get("item_name", "").strip()
            quantity = request.form.get("quantity")

            if not table_number or not item_name or not quantity:
                message = "All fields are required."
            else:
                try:
                    table_num = int(table_number)
                    qty = int(quantity)

                    conn = get_db_connection()
                    cursor = conn.cursor()

                    cursor.execute(
                        "SELECT price FROM menu WHERE LOWER(name) = LOWER(?)",
                        (item_name,)
                    )
                    menu_item = cursor.fetchone()

                    if menu_item:
                        price = menu_item["price"]
                        total_price = price * qty

                        cursor.execute("""
                            INSERT INTO orders (table_number, item_name, quantity, total_price, status)
                            VALUES (?, ?, ?, ?, ?)
                        """, (table_num, item_name, qty, total_price, "Pending"))

                        conn.commit()
                        message = f"Order added successfully! Total Price: ₹{total_price:.2f}"
                    else:
                        message = f"Item '{item_name}' not found in menu!"

                    conn.close()
                except Exception as e:
                    message = f"Error adding order: {str(e)}"

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM menu ORDER BY name")
        menu_items = cursor.fetchall()
        conn.close()

        return render_template("add_order.html", message=message, menu_items=menu_items)

    @app.route("/view_orders")
    def view_orders_page():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, table_number, item_name, quantity, total_price, status FROM orders ORDER BY id DESC")
        orders_rows = cursor.fetchall()
        conn.close()
        return render_template("view_orders.html", orders=orders_rows)

    @app.route("/complete_order/<int:order_id>", methods=["POST", "GET"])
    def complete_order_action(order_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE id = ?", (order_id,))
        order = cursor.fetchone()

        if order:
            cursor.execute("""
                INSERT INTO order_history (order_id, table_number, item_name, quantity, total_price)
                VALUES (?, ?, ?, ?, ?)
            """, (order["id"], order["table_number"], order["item_name"], order["quantity"], order["total_price"]))
            cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
            conn.commit()

        conn.close()
        return redirect(url_for("view_orders_page"))

    @app.route("/delete_order_action/<int:order_id>", methods=["POST", "GET"])
    def delete_order_action(order_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM orders WHERE id = ?", (order_id,))
        conn.commit()
        conn.close()
        return redirect(url_for("view_orders_page"))

    @app.route("/update_status", methods=["GET", "POST"])
    def update_status_page():
        message = None
        selected_order_id = request.args.get("order_id", "")

        if request.method == "POST":
            order_id = request.form.get("order_id")
            new_status = request.form.get("status")

            if not order_id or not new_status:
                message = "Order ID and status are required."
            else:
                try:
                    oid = int(order_id)
                    conn = get_db_connection()
                    cursor = conn.cursor()

                    cursor.execute("SELECT * FROM orders WHERE id = ?", (oid,))
                    order = cursor.fetchone()

                    if not order:
                        message = f"No order found with ID {oid}"
                    else:
                        if new_status == "Completed":
                            cursor.execute("""
                                INSERT INTO order_history (order_id, table_number, item_name, quantity, total_price)
                                VALUES (?, ?, ?, ?, ?)
                            """, (order["id"], order["table_number"], order["item_name"], order["quantity"], order["total_price"]))

                            cursor.execute("DELETE FROM orders WHERE id = ?", (oid,))
                            message = f"Order #{oid} marked as Completed and moved to Order History!"
                        else:
                            cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, oid))
                            message = f"Status updated to '{new_status}' for Order #{oid}!"

                        conn.commit()

                    conn.close()
                    selected_order_id = ""
                except Exception as e:
                    message = f"Error updating status: {str(e)}"

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, table_number, item_name, status FROM orders ORDER BY id DESC")
        active_orders = cursor.fetchall()
        conn.close()

        return render_template(
            "update_status.html",
            message=message,
            selected_order_id=selected_order_id,
            active_orders=active_orders
        )

    # -----------------------------
    # Reports & Archives
    # -----------------------------
    @app.route("/order_history")
    def order_history_page():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT history_id, order_id, table_number, item_name, quantity, total_price 
            FROM order_history 
            ORDER BY history_id DESC
        """)
        history_rows = cursor.fetchall()
        conn.close()
        return render_template("order_history.html", history=history_rows)

    @app.route("/sales_report")
    def sales_report_page():
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT SUM(total_price) AS total_sales FROM order_history")
        res_sales = cursor.fetchone()
        total_sales = res_sales["total_sales"] if res_sales and res_sales["total_sales"] is not None else 0.0

        cursor.execute("SELECT COUNT(*) AS total_orders FROM order_history")
        res_orders = cursor.fetchone()
        total_orders = res_orders["total_orders"] if res_orders else 0

        gst = total_sales * 0.05

        cursor.execute("""
            SELECT item_name, COUNT(*) AS count
            FROM order_history
            GROUP BY item_name
            ORDER BY count DESC
            LIMIT 1
        """)
        most_ordered_row = cursor.fetchone()
        most_ordered = f"{most_ordered_row['item_name']} ({most_ordered_row['count']} orders)" if most_ordered_row else "No data"

        conn.close()

        return render_template(
            "sales_report.html",
            total_orders=total_orders,
            total_sales=total_sales,
            gst=gst,
            most_ordered=most_ordered
        )

    # -----------------------------
    # API Status
    # -----------------------------
    @app.route("/api")
    def api_status():
        return jsonify({
            "message": "Restaurant Order Management System API is Running",
            "status": "Success"
        })

    # -----------------------------
    # Register API Blueprints
    # -----------------------------
    app.register_blueprint(auth, url_prefix="/auth")
    app.register_blueprint(admin, url_prefix="/admin")
    app.register_blueprint(menu, url_prefix="/menu")
    app.register_blueprint(orders, url_prefix="/orders")
    app.register_blueprint(history, url_prefix="/history")
    app.register_blueprint(billing, url_prefix="/billing")
    app.register_blueprint(payment, url_prefix="/payment")
    app.register_blueprint(tables, url_prefix="/tables")
    app.register_blueprint(kitchen, url_prefix="/kitchen")
    app.register_blueprint(waiter, url_prefix="/waiter")
    app.register_blueprint(dashboard, url_prefix="/dashboard")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)