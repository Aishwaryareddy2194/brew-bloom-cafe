import os
import sqlite3
from pathlib import Path
from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("APP_SECRET_KEY", "local-only-change-me")
DATABASE_PATH = os.environ.get("DATABASE_PATH", str(Path(__file__).parent / "cafe.db"))
API_KEY = os.environ.get("API_KEY")

MENU = [
    {"id": 1, "name": "Caramel Cloud Latte", "description": "Espresso, steamed milk and caramel foam.", "price": 180, "category": "Coffee", "emoji": "☕"},
    {"id": 2, "name": "Iced Mocha", "description": "Cold espresso, cocoa and creamy milk.", "price": 200, "category": "Coffee", "emoji": "🧋"},
    {"id": 3, "name": "Matcha Glow", "description": "Japanese matcha with silky oat milk.", "price": 220, "category": "Tea", "emoji": "🍵"},
    {"id": 4, "name": "Blueberry Cheesecake", "description": "Creamy cheesecake with blueberry compote.", "price": 240, "category": "Dessert", "emoji": "🫐"},
    {"id": 5, "name": "Butter Croissant", "description": "Flaky, golden and baked fresh every morning.", "price": 120, "category": "Bakery", "emoji": "🥐"},
    {"id": 6, "name": "Avocado Toast", "description": "Sourdough, smashed avocado and chilli flakes.", "price": 260, "category": "Food", "emoji": "🥑"},
]


def get_db():
    path = Path(DATABASE_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                total INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


def require_api_key():
    if API_KEY and request.headers.get("X-API-Key") != API_KEY:
        abort(401, description="A valid API key is required")


@app.get("/")
def home():
    return render_template("index.html", menu=MENU)


@app.get("/health")
def health():
    return jsonify(status="ok", application="Brew & Bloom Cafe"), 200


@app.post("/order")
def place_order():
    customer = request.form.get("customer", "").strip()
    item_id = request.form.get("item_id", type=int)
    quantity = request.form.get("quantity", type=int)
    item = next((product for product in MENU if product["id"] == item_id), None)

    if not customer or len(customer) > 80 or item is None or quantity is None or not 1 <= quantity <= 10:
        return render_template("success.html", error="Please check your name, menu item and quantity.", order=None), 400

    total = item["price"] * quantity
    with get_db() as db:
        cursor = db.execute(
            "INSERT INTO orders (customer, item_name, quantity, total) VALUES (?, ?, ?, ?)",
            (customer, item["name"], quantity, total),
        )
        order_id = cursor.lastrowid
    return render_template("success.html", error=None, order={
        "id": order_id, "customer": customer, "item": item["name"],
        "quantity": quantity, "total": total
    })


@app.get("/api/menu")
def api_menu():
    require_api_key()
    return jsonify(MENU), 200


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
