from flask import Blueprint, jsonify
from database import get_db_connection

dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/dashboard", methods=["GET"])
def dashboard_summary():

    conn = get_db_connection()
    cursor = conn.cursor()

    # Restaurants
    cursor.execute("SELECT COUNT(*) AS total FROM restaurants")
    total_restaurants = cursor.fetchone()["total"]

    # Users
    cursor.execute("SELECT COUNT(*) AS total FROM users WHERE role='admin'")
    total_admins = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM users WHERE role='waiter'")
    total_waiters = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM users WHERE role='kitchen'")
    total_kitchen = cursor.fetchone()["total"]

    # Menu
    cursor.execute("SELECT COUNT(*) AS total FROM menu")
    total_menu_items = cursor.fetchone()["total"]

    # Orders
    cursor.execute("SELECT COUNT(*) AS total FROM orders")
    total_orders = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM orders WHERE status='Pending'")
    pending_orders = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM orders WHERE status='Preparing'")
    preparing_orders = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM orders WHERE status='Ready'")
    ready_orders = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM orders WHERE status='Served'")
    served_orders = cursor.fetchone()["total"]

    # Revenue
    cursor.execute("SELECT IFNULL(SUM(grand_total),0) AS revenue FROM bills")
    total_revenue = cursor.fetchone()["revenue"]

    # Payments
    cursor.execute("SELECT COUNT(*) AS total FROM payments")
    total_payments = cursor.fetchone()["total"]

    conn.close()

    return jsonify({
        "restaurants": total_restaurants,
        "admins": total_admins,
        "waiters": total_waiters,
        "kitchen_staff": total_kitchen,
        "menu_items": total_menu_items,
        "orders": total_orders,
        "pending_orders": pending_orders,
        "preparing_orders": preparing_orders,
        "ready_orders": ready_orders,
        "served_orders": served_orders,
        "payments": total_payments,
        "total_revenue": total_revenue
    })