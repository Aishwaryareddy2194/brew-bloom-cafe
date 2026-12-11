import pytest
import app as cafe


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(cafe, "DATABASE_PATH", str(tmp_path / "test_cafe.db"))
    monkeypatch.setattr(cafe, "API_KEY", None)
    cafe.init_db()
    with cafe.app.test_client() as test_client:
        yield test_client


def test_home_shows_cafe_menu(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Brew & Bloom" in response.data
    assert b"Caramel Cloud Latte" in response.data


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_customer_can_place_order(client):
    response = client.post("/order", data={
        "customer": "Asha", "item_id": "1", "quantity": "2"
    })
    assert response.status_code == 200
    assert b"Order received" in response.data
    assert b"360" in response.data


def test_reject_invalid_quantity(client):
    response = client.post("/order", data={
        "customer": "Asha", "item_id": "1", "quantity": "99"
    })
    assert response.status_code == 400


def test_api_menu_requires_key_when_configured(client, monkeypatch):
    monkeypatch.setattr(cafe, "API_KEY", "test-key")
    denied = client.get("/api/menu")
    assert denied.status_code == 401
    allowed = client.get("/api/menu", headers={"X-API-Key": "test-key"})
    assert allowed.status_code == 200
    assert len(allowed.json) == 6
