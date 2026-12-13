
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
import os

app = FastAPI(title="Online Store API")


def connect():
    os.makedirs("data", exist_ok=True)
    db = sqlite3.connect("data/store.db")
    db.row_factory = sqlite3.Row
    return db


def init_db():
    db = connect()

    db.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total REAL NOT NULL
        )
    """)

    db.commit()
    db.close()


init_db()


class Product(BaseModel):
    name: str
    price: float
    stock: int


class Order(BaseModel):
    product_id: int
    quantity: int


@app.post("/products")
def create_product(product: Product):
    if product.price <= 0 or product.stock < 0:
        raise HTTPException(400, "Invalid product data")

    db = connect()
    cursor = db.execute(
        "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
        (product.name, product.price, product.stock)
    )
    db.commit()
    product_id = cursor.lastrowid
    db.close()

    return {"id": product_id, "message": "Product created"}


@app.get("/products")
def get_products():
    db = connect()
    products = db.execute("SELECT * FROM products").fetchall()
    db.close()

    return [dict(p) for p in products]


@app.get("/products/{product_id}")
def get_product(product_id: int):
    db = connect()
    product = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()
    db.close()

    if not product:
        raise HTTPException(404, "Product not found")

    return dict(product)


@app.put("/products/{product_id}")
def update_product(product_id: int, product: Product):
    if product.price <= 0 or product.stock < 0:
        raise HTTPException(400, "Invalid product data")

    db = connect()
    cursor = db.execute(
        "UPDATE products SET name=?, price=?, stock=? WHERE id=?",
        (product.name, product.price, product.stock, product_id)
    )
    db.commit()
    db.close()

    if cursor.rowcount == 0:
        raise HTTPException(404, "Product not found")

    return {"message": "Product updated"}


@app.delete("/products/{product_id}")
def delete_product(product_id: int):
    db = connect()
    cursor = db.execute(
        "DELETE FROM products WHERE id=?", (product_id,)
    )
    db.commit()
    db.close()

    if cursor.rowcount == 0:
        raise HTTPException(404, "Product not found")

    return {"message": "Product deleted"}


@app.post("/orders")
def create_order(order: Order):
    if order.quantity <= 0:
        raise HTTPException(400, "Invalid quantity")

    db = connect()
    product = db.execute(
        "SELECT * FROM products WHERE id=?", (order.product_id,)
    ).fetchone()

    if not product or product["stock"] < order.quantity:
        db.close()
        raise HTTPException(400, "Product unavailable")

    total = round(product["price"] * order.quantity, 2)

    db.execute(
        "UPDATE products SET stock=stock-? WHERE id=?",
        (order.quantity, order.product_id)
    )

    cursor = db.execute(
        "INSERT INTO orders (total) VALUES (?)", (total,)
    )

    db.commit()
    order_id = cursor.lastrowid
    db.close()

    return {"order_id": order_id, "total": total}


@app.get("/orders")
def get_orders():
    db = connect()
    orders = db.execute("SELECT * FROM orders").fetchall()
    db.close()

    return [dict(o) for o in orders]


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    db = connect()
    order = db.execute(
        "SELECT * FROM orders WHERE id=?", (order_id,)
    ).fetchone()
    db.close()

    if not order:
        raise HTTPException(404, "Order not found")

    return dict(order)


@app.get("/orders/{order_id}/discount")
def calculate_discount(order_id: int):
    db = connect()
    order = db.execute(
        "SELECT * FROM orders WHERE id=?", (order_id,)
    ).fetchone()
    db.close()

    if not order:
        raise HTTPException(404, "Order not found")

    discount = order["total"] * 0.10 if order["total"] >= 200 else 0
    final_total = order["total"] - discount

    return {
        "original_total": order["total"],
        "discount": round(discount, 2),
        "final_total": round(final_total, 2)
    }


@app.get("/statistics")
def statistics():
    db = connect()
    result = db.execute("""
        SELECT COUNT(*) AS orders_count,
               COALESCE(SUM(total), 0) AS revenue,
               COALESCE(AVG(total), 0) AS average_order
        FROM orders
    """).fetchone()
    db.close()

    return {
        "orders_count": result["orders_count"],
        "revenue": round(result["revenue"], 2),
        "average_order": round(result["average_order"], 2)
    }
