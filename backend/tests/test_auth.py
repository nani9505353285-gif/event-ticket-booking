
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_register_user():
    user = {
        "name": "Hari",
        "email": "hari@example.com",
        "password": "TestPassword123"
    }

    response = client.post(
        "/api/auth/register", json=user
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == user["name"]
    assert data["email"] == user["email"]
    assert "id" in data
    assert "password" not in data
    assert "password_hash" not in data


def test_duplicate_email():
    user = {
        "name": "Hari",
        "email": "hari@example.com",
        "password": "TestPassword123"
    }

    first = client.post(
        "/api/auth/register", json=user
    )

    assert first.status_code == 201

    second = client.post(
        "/api/auth/register", json=user
    )

    assert second.status_code == 409


def test_short_password():
    user = {
        "name": "Hari",
        "email": "hari@example.com",
        "password": "123"
    }

    response = client.post(
        "/api/auth/register", json=user
    )

    assert response.status_code == 422
