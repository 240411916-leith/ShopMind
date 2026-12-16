from flask import Flask, render_template, jsonify, request, session
from database import get_connection
from users import register_user, login_user
import secrets
from cart import add_to_cart, get_cart, remove_from_cart
from favorites import add_favorite, remove_favorite, get_favorites
from recommendation import save_recommendations
app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/products")
def get_products():
    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    products.id,
                    products.name,
                    products.price,
                    products.image,
                    products.stock,
                    categories.name
                FROM products
                JOIN categories
                ON products.category_id = categories.id
                ORDER BY products.id;
            """)

            rows = cursor.fetchall()

            products = []

            for row in rows:
                products.append({
                    "id": row[0],
                    "name": row[1],
                    "price": float(row[2]),
                    "image": row[3],
                    "stock": row[4],
                    "category": row[5]
                })

            return jsonify(products)

@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json()

    full_name = data.get("full_name", "")
    email = data.get("email", "")
    password = data.get("password", "")

    if register_user(full_name, email, password):
        return jsonify({
            "success": True,
            "message": "Kayıt başarılı!"
        }), 201

    return jsonify({
        "success": False,
        "message": "Bilgilerinizi kontrol edin."
    }), 400


@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json()

    email = data.get("email", "")
    password = data.get("password", "")

    user = login_user(email, password)

    if user:
        session.clear()
        session["user_id"] = user["id"]
        session["full_name"] = user["full_name"]

        return jsonify({
            "success": True,
            "message": "Giriş başarılı!",
            "user": user
        })

    return jsonify({
        "success": False,
        "message": "E-posta veya şifre hatalı!"
    }), 401


@app.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Çıkış yapıldı."
    })


@app.route("/api/me")
def current_user():

    if "user_id" in session:
        return jsonify({
            "logged_in": True,
            "full_name": session["full_name"]
        })

    return jsonify({
        "logged_in": False
    })
@app.route("/api/cart", methods=["GET"])
def cart_items():

    if "user_id" not in session:
        return jsonify({"error": "Giriş yapmalısınız"}), 401

    items = get_cart(session["user_id"])

    return jsonify([
        {
            "product_id": item[0],
            "quantity": item[1]
        }
        for item in items
    ])


@app.route("/api/cart/add", methods=["POST"])
def cart_add():

    if "user_id" not in session:
        return jsonify({"error": "Giriş yapmalısınız"}), 401

    data = request.get_json()
    product_id = data.get("product_id")

    if type(product_id) is not int or product_id < 1:
        return jsonify({"error": "Geçersiz ürün"}), 400

    add_to_cart(session["user_id"], product_id)

    return jsonify({
        "success": True,
        "message": "Ürün sepete eklendi!"
    })


@app.route("/api/cart/remove", methods=["POST"])
def cart_remove():

    if "user_id" not in session:
        return jsonify({"error": "Giriş yapmalısınız"}), 401

    data = request.get_json()
    product_id = data.get("product_id")

    if type(product_id) is not int or product_id < 1:
        return jsonify({"error": "Geçersiz ürün"}), 400

    remove_from_cart(session["user_id"], product_id)

    return jsonify({"success": True})
@app.route("/api/favorites", methods=["GET"])
def favorites_list():

    if "user_id" not in session:
        return jsonify({"error": "Giriş yapmalısınız"}), 401

    favorites = get_favorites(session["user_id"])

    return jsonify(favorites)


@app.route("/api/favorites/add", methods=["POST"])
def favorite_add():

    if "user_id" not in session:
        return jsonify({"error": "Giriş yapmalısınız"}), 401

    data = request.get_json()
    product_id = data.get("product_id")

    if type(product_id) is not int or product_id < 1:
        return jsonify({"error": "Geçersiz ürün"}), 400

    add_favorite(session["user_id"], product_id)

    return jsonify({"success": True})


@app.route("/api/favorites/remove", methods=["POST"])
def favorite_remove():

    if "user_id" not in session:
        return jsonify({"error": "Giriş yapmalısınız"}), 401

    data = request.get_json()
    product_id = data.get("product_id")

    if type(product_id) is not int or product_id < 1:
        return jsonify({"error": "Geçersiz ürün"}), 400

    remove_favorite(session["user_id"], product_id)

    return jsonify({"success": True})
@app.route("/api/view", methods=["POST"])
def record_view():

    if "user_id" not in session:
        return jsonify({"success": False}), 401

    data = request.get_json()
    product_id = data.get("product_id")

    if type(product_id) is not int or product_id < 1:
        return jsonify({"success": False}), 400

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                INSERT INTO interactions
                (user_id, product_id, interaction_type)
                SELECT %s, id, 'view'
                FROM products
                WHERE id = %s
            """, (session["user_id"], product_id))

            if cursor.rowcount == 0:
                return jsonify({"success": False}), 404

    return jsonify({"success": True})
@app.route("/api/recommendations", methods=["GET"])
def get_recommendations():

    if "user_id" not in session:
        return jsonify([])

    with get_connection() as connection:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT
                    p.id,
                    p.name,
                    p.price,
                    p.image,
                    r.score
                FROM recommendations r
                JOIN products p
                ON r.product_id = p.id
                WHERE r.user_id = %s
                ORDER BY r.score DESC
                LIMIT 3
            """, (session["user_id"],))

            rows = cursor.fetchall()

    return jsonify([
        {
            "id": row[0],
            "name": row[1],
            "price": float(row[2]),
            "image": row[3],
            "score": float(row[4])
        }
        for row in rows
    ])
@app.route("/api/recommendations/update", methods=["POST"])
def update_recommendations():

    if "user_id" not in session:
        return jsonify({"success": False}), 401

    user_id = session["user_id"]

    save_recommendations(user_id)

    return jsonify({
        "success": True,
        "message": "Öneriler güncellendi."
    })


if __name__ == "__main__":
    print("SHOPMIND SERVER STARTED")
    print(__file__)
    print(app.url_map)

    app.run(host="127.0.0.1", port=5002, debug=False)
