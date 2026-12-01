from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_get_items():
    response = client.get("/items")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_create_item():
    payload = {
        "name": "Тестовый товар",
        "sku": "TEST-001",
        "price": 1500.0,
        "quantity": 5,
    }
    response = client.post("/items/", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Тестовый товар"
    assert data["sku"] == "TEST-001"