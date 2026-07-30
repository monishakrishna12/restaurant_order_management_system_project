from flask import Blueprint, request, jsonify
from database import get_db_connection

menu = Blueprint("menu", __name__)

# Add Restaurant
@menu.route("/add_restaurant", methods=["POST"])
def add_restaurant():
    data = request.json

    restaurant_name = data["restaurant_name"]
    address = data["address"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO restaurants (restaurant_name, address)
    VALUES (?, ?)
    """, (restaurant_name, address))

    conn.commit()
    conn.close()

    return jsonify({"message": "Restaurant Added Successfully"})


# Add Menu Item
@menu.route("/add_menu", methods=["POST"])
def add_menu():

    data = request.json

    restaurant_id = data["restaurant_id"]
    name = data["name"]
    price = data["price"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO menu (restaurant_id, name, price)
    VALUES (?, ?, ?)
    """, (restaurant_id, name, price))

    conn.commit()
    conn.close()

    return jsonify({"message": "Menu Item Added Successfully"})

# View Menu
@menu.route("/view_menu/<int:restaurant_id>", methods=["GET"])
def view_menu(restaurant_id):

    print("View Menu API Called")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM menu
    WHERE restaurant_id = ?
    """, (restaurant_id,))

    menu_items = cursor.fetchall()

    conn.close()

    menu_list = []

    for item in menu_items:
        menu_list.append({
            "id": item["id"],
            "restaurant_id": item["restaurant_id"],
            "name": item["name"],
            "price": item["price"]
        })

    return jsonify(menu_list)

print("menu.py loaded successfully")

# Update Menu Item
@menu.route("/update_menu/<int:menu_id>", methods=["PUT"])
def update_menu(menu_id):

    data = request.json

    name = data["name"]
    price = data["price"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE menu
    SET name = ?, price = ?
    WHERE id = ?
    """, (name, price, menu_id))

    conn.commit()
    conn.close()

    return jsonify({"message": "Menu Item Updated Successfully"})

# Delete Menu Item
@menu.route("/delete_menu/<int:menu_id>", methods=["DELETE"])
def delete_menu(menu_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM menu
    WHERE id = ?
    """, (menu_id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Menu Item Deleted Successfully"})

# Delete Restaurant
@menu.route("/delete_restaurant/<int:restaurant_id>", methods=["DELETE"])
def delete_restaurant(restaurant_id):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    DELETE FROM restaurants
    WHERE id = ?
    """, (restaurant_id,))

    conn.commit()
    conn.close()

    return jsonify({"message": "Restaurant Deleted Successfully"})

# Search Menu
@menu.route("/search_menu/<string:keyword>", methods=["GET"])
def search_menu(keyword):

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM menu
    WHERE name LIKE ?
    """, ('%' + keyword + '%',))

    menu_items = cursor.fetchall()

    conn.close()

    result = []

    for item in menu_items:
        result.append({
            "id": item["id"],
            "restaurant_id": item["restaurant_id"],
            "name": item["name"],
            "price": item["price"]
        })

    return jsonify(result)