from flask import Blueprint, request, jsonify
from database import get_db_connection

tables = Blueprint("tables", __name__)


# Add Table
@tables.route("/add_table", methods=["POST"])
def add_table():

    data = request.get_json()

    restaurant_id = data.get("restaurant_id")
    table_number = data.get("table_number")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO restaurant_tables
        (restaurant_id, table_number)
        VALUES (?, ?)
    """, (
        restaurant_id,
        table_number
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Table added successfully"}), 201


# View Tables
@tables.route("/view_tables", methods=["GET"])
def view_tables():

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM restaurant_tables
        ORDER BY table_number
    """)

    tables_list = cursor.fetchall()

    conn.close()

    result = []

    for table in tables_list:
        result.append(dict(table))

    return jsonify(result)


# Update Table Status
@tables.route("/update_table_status/<int:table_id>", methods=["PUT"])
def update_table_status(table_id):

    data = request.get_json()

    status = data.get("status")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE restaurant_tables
        SET status=?
        WHERE id=?
    """, (
        status,
        table_id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Table status updated successfully"})


# Delete Table
@tables.route("/delete_table/<int:table_id>", methods=["DELETE"])
def delete_table(table_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM restaurant_tables
        WHERE id=?
    """, (table_id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Table deleted successfully"})