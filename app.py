import os
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-shop-secret-key")

PRODUCTS = [
    {
        "id": 1,
        "name": "Wireless Headphones",
        "price": 59.99,
        "category": "Audio",
        "badge": "WH",
        "color": "#4f46e5",
        "description": "Over-ear Bluetooth headphones with 30-hour battery life.",
    },
    {
        "id": 2,
        "name": "Mechanical Keyboard",
        "price": 84.50,
        "category": "Accessories",
        "badge": "MK",
        "color": "#0891b2",
        "description": "Compact tactile keyboard with durable PBT keycaps.",
    },
    {
        "id": 3,
        "name": "Ceramic Coffee Mug",
        "price": 14.00,
        "category": "Lifestyle",
        "badge": "CM",
        "color": "#d97706",
        "description": "12 oz matte stoneware mug crafted for everyday brewing.",
    },
    {
        "id": 4,
        "name": "Canvas Backpack",
        "price": 49.00,
        "category": "Bags",
        "badge": "CB",
        "color": "#059669",
        "description": "Water-resistant daily pack with a padded 15-inch laptop sleeve.",
    },
    {
        "id": 5,
        "name": "Desk Lamp",
        "price": 34.99,
        "category": "Home",
        "badge": "DL",
        "color": "#7c3aed",
        "description": "Minimalist LED lamp with three brightness and warmth modes.",
    },
    {
        "id": 6,
        "name": "Stainless Water Bottle",
        "price": 22.00,
        "category": "Lifestyle",
        "badge": "WB",
        "color": "#e11d48",
        "description": "Double-wall insulated bottle that keeps drinks cold for 24 hours.",
    },
]

PRODUCTS_BY_ID = {p["id"]: p for p in PRODUCTS}


def get_cart():
    return session.get("cart", {})


@app.context_processor
def inject_globals():
    cart = get_cart()
    return {
        "cart_count": sum(cart.values()),
        "current_user": session.get("user"),
    }


@app.route("/")
def home():
    return render_template("home.html", featured=PRODUCTS[:3])


@app.route("/products")
def products():
    category = request.args.get("category", "").strip()
    categories = sorted({p["category"] for p in PRODUCTS})
    if category:
        filtered = [p for p in PRODUCTS if p["category"] == category]
    else:
        filtered = PRODUCTS
    return render_template(
        "products.html",
        products=filtered,
        categories=categories,
        selected_category=category,
    )


@app.route("/cart")
def cart():
    raw_cart = get_cart()
    items = []
    total = 0.0
    for pid_str, qty in raw_cart.items():
        product = PRODUCTS_BY_ID.get(int(pid_str))
        if not product:
            continue
        subtotal = round(product["price"] * qty, 2)
        total += subtotal
        items.append({"product": product, "qty": qty, "subtotal": subtotal})
    return render_template("cart.html", items=items, total=round(total, 2))


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    product = PRODUCTS_BY_ID.get(product_id)
    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("products"))
    cart_data = dict(get_cart())
    key = str(product_id)
    cart_data[key] = cart_data.get(key, 0) + 1
    session["cart"] = cart_data
    flash(f"Added {product['name']} to your cart.", "success")
    return redirect(request.referrer or url_for("products"))


@app.route("/cart/update/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    action = request.form.get("action")
    cart_data = dict(get_cart())
    key = str(product_id)
    if key in cart_data:
        if action == "inc":
            cart_data[key] += 1
        elif action == "dec":
            cart_data[key] -= 1
            if cart_data[key] <= 0:
                del cart_data[key]
        session["cart"] = cart_data
    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart_data = dict(get_cart())
    key = str(product_id)
    if key in cart_data:
        del cart_data[key]
        session["cart"] = cart_data
        flash("Item removed from cart.", "success")
    return redirect(url_for("cart"))


@app.route("/cart/clear", methods=["POST"])
def clear_cart():
    session["cart"] = {}
    flash("Cart cleared.", "success")
    return redirect(url_for("cart"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        if not username or not password:
            flash("Please enter both a username and password.", "error")
            return render_template("login.html", username=username), 400
        session["user"] = username
        flash(f"Welcome back, {username}!", "success")
        return redirect(url_for("home"))
    return render_template("login.html", username="")


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user", None)
    flash("You have been signed out.", "success")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
