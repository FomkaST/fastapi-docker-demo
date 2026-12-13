
import pytest
from fastapi.testclient import TestClient
from main import app, connect

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_database():
    db = connect()
    db.execute("DELETE FROM orders")
    db.execute("DELETE FROM products")
    db.execute("DELETE FROM sqlite_sequence")
    db.commit()
    db.close()


def test_create_product():
    response = client.post("/products", json={
        "name": "Laptop",
        "price": 1000,
        "stock": 10
    })
    assert response.status_code == 200
    assert response.json()["id"] == 1


def test_get_products():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    response = client.get("/products")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_product():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    response = client.get("/products/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Laptop"


def test_update_product():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    response = client.put("/products/1", json={
        "name": "Phone", "price": 500, "stock": 5
    })
    assert response.status_code == 200


def test_delete_product():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    response = client.delete("/products/1")
    assert response.status_code == 200


def test_create_order():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    response = client.post("/orders", json={
        "product_id": 1, "quantity": 2
    })
    assert response.status_code == 200
    assert response.json()["total"] == 2000


def test_get_orders():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    client.post("/orders", json={
        "product_id": 1, "quantity": 2
    })
    response = client.get("/orders")
    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_order():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    client.post("/orders", json={
        "product_id": 1, "quantity": 2
    })
    response = client.get("/orders/1")
    assert response.status_code == 200
    assert response.json()["total"] == 2000


def test_calculate_discount():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    client.post("/orders", json={
        "product_id": 1, "quantity": 2
    })
    response = client.get("/orders/1/discount")
    assert response.status_code == 200
    assert response.json()["discount"] == 200
    assert response.json()["final_total"] == 1800


def test_statistics():
    client.post("/products", json={
        "name": "Laptop", "price": 1000, "stock": 10
    })
    client.post("/orders", json={
        "product_id": 1, "quantity": 2
    })
    response = client.get("/statistics")
    assert response.status_code == 200
    assert response.json()["orders_count"] == 1
    assert response.json()["revenue"] == 2000
