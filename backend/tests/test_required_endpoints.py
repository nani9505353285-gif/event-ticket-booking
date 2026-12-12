
from contextlib import closing

from fastapi.testclient import TestClient

from app.main import app
from app.database import get_connection


client = TestClient(app)


def setup_accounts_and_event():
    accounts = [
        {
            "name": "Test Administrator",
            "email": "admin87@example.com",
            "password": "TestPassword123"
        },
        {
            "name": "Test Customer",
            "email": "customer87@example.com",
            "password": "TestPassword123"
        }
    ]

    for account in accounts:
        response = client.post(
            "/api/auth/register",
            json=account
        )
        assert response.status_code == 201

    with closing(get_connection()) as connection:
        connection.execute(
            "UPDATE users SET role = ? WHERE email = ?",
            ("admin", "admin87@example.com")
        )
        connection.commit()

    headers = []

    for account in accounts:
        response = client.post(
            "/api/auth/login",
            json={
                "email": account["email"],
                "password": account["password"]
            }
        )

        assert response.status_code == 200

        token = response.json()["access_token"]

        headers.append({
            "Authorization": f"Bearer {token}"
        })

    admin_headers, user_headers = headers

    response = client.post(
        "/api/events",
        headers=admin_headers,
        json={
            "event_code": "REQUIRED001",
            "name": "API Test Concert",
            "category": "Music",
            "location": "Hyderabad",
            "date": "2099-12-31",
            "time": "18:00",
            "price": 500,
            "available_tickets": 100
        }
    )

    assert response.status_code == 201

    return (
        response.json()["id"],
        admin_headers,
        user_headers
    )


def get_available_seats(event_id):
    with closing(get_connection()) as connection:
        event = connection.execute(
            "SELECT available_tickets FROM events WHERE id = ?",
            (event_id,)
        ).fetchone()

        return event["available_tickets"]


def test_required_booking_endpoint():
    event_id, _, user_headers = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/book",
        headers=user_headers,
        json={"tickets": 2}
    )

    assert response.status_code == 201
    assert response.json()["total_price"] == 1000
    assert get_available_seats(event_id) == 98


def test_required_booking_rejects_zero():
    event_id, _, user_headers = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/book",
        headers=user_headers,
        json={"tickets": 0}
    )

    assert response.status_code == 422
    assert get_available_seats(event_id) == 100


def test_required_booking_rejects_fraction():
    event_id, _, user_headers = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/book",
        headers=user_headers,
        json={"tickets": 1.5}
    )

    assert response.status_code == 422
    assert get_available_seats(event_id) == 100


def test_required_booking_rejects_excess_tickets():
    event_id, _, user_headers = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/book",
        headers=user_headers,
        json={"tickets": 101}
    )

    assert response.status_code == 400
    assert get_available_seats(event_id) == 100


def test_required_booking_requires_login():
    event_id, _, _ = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2}
    )

    assert response.status_code == 401


def test_required_my_bookings_endpoint():
    event_id, _, user_headers = setup_accounts_and_event()

    booking = client.post(
        "/api/bookings",
        headers=user_headers,
        json={
            "event_id": event_id,
            "quantity": 2
        }
    )

    assert booking.status_code == 201

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["quantity"] == 2


def test_required_my_bookings_requires_login():
    response = client.get("/api/bookings/me")

    assert response.status_code == 401


def test_admin_can_add_seats():
    event_id, admin_headers, _ = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers=admin_headers,
        json={"seats": 50}
    )

    assert response.status_code == 200
    assert get_available_seats(event_id) == 150


def test_normal_user_cannot_add_seats():
    event_id, _, user_headers = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers=user_headers,
        json={"seats": 50}
    )

    assert response.status_code == 403
    assert get_available_seats(event_id) == 100


def test_add_seats_requires_login():
    event_id, _, _ = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50}
    )

    assert response.status_code == 401


def test_add_seats_rejects_zero():
    event_id, admin_headers, _ = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers=admin_headers,
        json={"seats": 0}
    )

    assert response.status_code == 422
    assert get_available_seats(event_id) == 100


def test_add_seats_rejects_negative():
    event_id, admin_headers, _ = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers=admin_headers,
        json={"seats": -10}
    )

    assert response.status_code == 422
    assert get_available_seats(event_id) == 100


def test_add_seats_rejects_fraction():
    event_id, admin_headers, _ = setup_accounts_and_event()

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        headers=admin_headers,
        json={"seats": 2.5}
    )

    assert response.status_code == 422
    assert get_available_seats(event_id) == 100


def test_add_seats_event_not_found():
    _, admin_headers, _ = setup_accounts_and_event()

    response = client.post(
        "/api/events/999999/add-seats",
        headers=admin_headers,
        json={"seats": 50}
    )

    assert response.status_code == 404
