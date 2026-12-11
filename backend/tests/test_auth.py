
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

def register_sample_user():
    response = client.post(
        "/api/auth/register",
        json={
            "name": "Hari",
            "email": "hari@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201


def test_login_success():
    register_sample_user()

    response = client.post(
        "/api/auth/login",
        json={
            "email": "hari@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password():
    register_sample_user()

    response = client.post(
        "/api/auth/login",
        json={
            "email": "hari@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_login_unknown_user():
    response = client.post(
        "/api/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 401


def test_login_invalid_email():
    response = client.post(
        "/api/auth/login",
        json={
            "email": "invalid-email",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 422

def sample_event():
    return {
        "event_code": "EVT501",
        "name": "Music Concert",
        "category": "Music",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": 500,
        "available_tickets": 100
    }


def get_user_token():
    register_sample_user()

    response = client.post(
        "/api/auth/login",
        json={
            "email": "hari@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def test_create_event_without_token():
    response = client.post(
        "/api/events",
        json=sample_event()
    )

    assert response.status_code == 401


def test_create_event_invalid_token():
    response = client.post(
        "/api/events",
        json=sample_event(),
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_normal_user_cannot_create_event():
    token = get_user_token()

    response = client.post(
        "/api/events",
        json=sample_event(),
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403


def test_update_event_without_token():
    response = client.put(
        "/api/events/1",
        json=sample_event()
    )

    assert response.status_code == 401


def test_delete_event_without_token():
    response = client.delete("/api/events/1")

    assert response.status_code == 401

def sample_event():
    return {
        "event_code": "EVT501",
        "name": "Music Concert",
        "category": "Music",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": 500,
        "available_tickets": 100
    }


def get_user_token():
    register_sample_user()

    response = client.post(
        "/api/auth/login",
        json={
            "email": "hari@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]


def test_create_event_without_token():
    response = client.post(
        "/api/events",
        json=sample_event()
    )

    assert response.status_code == 401


def test_create_event_invalid_token():
    response = client.post(
        "/api/events",
        json=sample_event(),
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_normal_user_cannot_create_event():
    token = get_user_token()

    response = client.post(
        "/api/events",
        json=sample_event(),
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 403


def test_update_event_without_token():
    response = client.put(
        "/api/events/1",
        json=sample_event()
    )

    assert response.status_code == 401


def test_delete_event_without_token():
    response = client.delete("/api/events/1")

    assert response.status_code == 401

def test_get_current_user_profile():
    client.post(
        "/api/auth/register",
        json={
            "name": "Profile User",
            "email": "profile@example.com",
            "password": "TestPassword123"
        }
    )

    login = client.post(
        "/api/auth/login",
        json={
            "email": "profile@example.com",
            "password": "TestPassword123"
        }
    )

    token = login.json()["access_token"]

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Profile User"
    assert data["email"] == "profile@example.com"
    assert data["role"] == "user"
    assert "password_hash" not in data


def test_get_profile_without_login():
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_get_profile_with_invalid_token():
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401
