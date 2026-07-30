import os
import bcrypt
import jwt
import datetime

from dotenv import load_dotenv
from flask import Blueprint, request, jsonify
from database import get_db_connection

# Load environment variables
load_dotenv()

auth = Blueprint("auth", __name__)

# Read Secret Key from .env
SECRET_KEY = os.getenv("SECRET_KEY")


# ----------------------------
# Register User
# ----------------------------
@auth.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")
    role = data.get("role")
    restaurant_id = data.get("restaurant_id")

    if not username or not password or not role:
        return jsonify({"message": "Missing required fields"}), 400

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=?",
        (username,)
    )

    if cursor.fetchone():
        conn.close()
        return jsonify({"message": "Username already exists"}), 400

    cursor.execute("""
        INSERT INTO users
        (username, password, role, restaurant_id)
        VALUES (?, ?, ?, ?)
    """,
    (
        username,
        hashed_password,
        role,
        restaurant_id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "User registered successfully"}), 201


# ----------------------------
# Login
# ----------------------------
@auth.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    username = data.get("username")
    password = data.get("password")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE username=?",
        (username,)
    )

    user = cursor.fetchone()

    conn.close()

    if user and bcrypt.checkpw(
        password.encode(),
        user["password"].encode()
    ):

        token = jwt.encode(
            {
                "id": user["id"],
                "username": user["username"],
                "role": user["role"],
                "restaurant_id": user["restaurant_id"],
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24)
            },
            SECRET_KEY,
            algorithm="HS256"
        )

        return jsonify({
            "message": "Login Successful",
            "token": token,
            "role": user["role"]
        })

    return jsonify({
        "message": "Invalid Username or Password"
    }), 401


# ----------------------------
# Profile
# ----------------------------
@auth.route("/profile/<int:user_id>", methods=["GET"])
def profile(user_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, username, role, restaurant_id
        FROM users
        WHERE id=?
        """,
        (user_id,)
    )

    user = cursor.fetchone()

    conn.close()

    if not user:
        return jsonify({"message": "User not found"}), 404

    return jsonify(dict(user))