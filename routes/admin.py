import bcrypt
from flask import Blueprint, request, jsonify
from database import get_db_connection
from auth_middleware import token_required

admin = Blueprint("admin", __name__)

@admin.route("/create_admin", methods=["POST"])
@token_required
def create_admin(current_user):
    data = request.json

    username = data["username"]
    password = data["password"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO users(username, password, role)
    VALUES (?, ?, ?)
    """, (username, password, "admin"))

    conn.commit()
    conn.close()

    return jsonify({"message": "Admin Created Successfully"})