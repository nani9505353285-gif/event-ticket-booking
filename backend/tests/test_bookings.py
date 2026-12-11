
from fastapi.testclient import TestClient
from contextlib import closing
from app.main import app
from app.database import get_connection

client = TestClient(app)


def test_book_tickets():
    client.post("/api/auth/register", json={
        "name": "Hari",
        "email": "hari@example.com",
        "password": "TestPassword123"
    })

    login = client.post("/api/auth/login", json={
        "email": "hari@example.com",
        "password": "TestPassword123"
    })

    assert login.status_code == 200
    token = login.json()["access_token"]

    with closing(get_connection()) as connection:
        cursor = connection.execute(
            """
            INSERT INTO events
            (event_code, name, category, location,
             date, price, available_tickets)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            ("EVT101", "Music Concert", "Music",
             "Hyderabad", "2027-02-20", 500, 100)
        )
        event_id = cursor.lastrowid
        connection.commit()

    response = client.post(
        "/api/bookings",
        json={
            "event_id": event_id,
            "quantity": 2
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 201
    assert response.json()["quantity"] == 2
    assert response.json()["total_price"] == 1000

    events = client.get("/api/events").json()
    assert events[0]["available_tickets"] == 98
    
def prepare_booking():
    client.post("/api/auth/register", json={
        "name": "Hari",
        "email": "hari@example.com",
        "password": "TestPassword123"
    })

    login = client.post("/api/auth/login", json={
        "email": "hari@example.com",
        "password": "TestPassword123"
    })

    token = login.json()["access_token"]

    with closing(get_connection()) as connection:
        cursor = connection.execute(
            """
            INSERT INTO events
            (event_code, name, category, location,
             date, price, available_tickets)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            ("EVT102", "Music Concert", "Music",
             "Hyderabad", "2027-02-20", 500, 10)
        )
        event_id = cursor.lastrowid
        connection.commit()

    return event_id, {
        "Authorization": f"Bearer {token}"
    }


def test_insufficient_tickets():
    event_id, headers = prepare_booking()

    response = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": 20},
        headers=headers
    )

    assert response.status_code == 400
    events = client.get("/api/events").json()
    assert events[0]["available_tickets"] == 10


def test_zero_quantity():
    event_id, headers = prepare_booking()

    response = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": 0},
        headers=headers
    )

    assert response.status_code == 422


def test_negative_quantity():
    event_id, headers = prepare_booking()

    response = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": -2},
        headers=headers
    )

    assert response.status_code == 422


def test_booking_without_login():
    event_id, _ = prepare_booking()

    response = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": 2}
    )

    assert response.status_code == 401


def test_booking_missing_event():
    _, headers = prepare_booking()

    response = client.post(
        "/api/bookings",
        json={"event_id": 999, "quantity": 2},
        headers=headers
    )

    assert response.status_code == 404

def test_booking_history():
    event_id, headers = prepare_booking()

    booking = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": 2},
        headers=headers
    )

    assert booking.status_code == 201

    response = client.get(
        "/api/bookings",
        headers=headers
    )

    assert response.status_code == 200
    bookings = response.json()

    assert len(bookings) == 1
    assert bookings[0]["event_id"] == event_id
    assert bookings[0]["quantity"] == 2
    assert bookings[0]["total_price"] == 1000


def test_empty_booking_history():
    _, headers = prepare_booking()

    response = client.get(
        "/api/bookings",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json() == []


def test_booking_history_without_login():
    response = client.get("/api/bookings")

    assert response.status_code == 401

def test_booking_history_privacy():
    event_id, headers = prepare_booking()

    booking = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": 2},
        headers=headers
    )

    assert booking.status_code == 201

    registration = client.post(
        "/api/auth/register",
        json={
            "name": "Second User",
            "email": "second@example.com",
            "password": "TestPassword456"
        }
    )

    assert registration.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={
            "email": "second@example.com",
            "password": "TestPassword456"
        }
    )

    assert login.status_code == 200

    second_token = login.json()["access_token"]

    response = client.get(
        "/api/bookings",
        headers={
            "Authorization": f"Bearer {second_token}"
        }
    )

    assert response.status_code == 200
    assert response.json() == []

def test_cannot_delete_booked_event():
    event_id, headers = prepare_booking()

    booking = client.post(
        "/api/bookings",
        json={"event_id": event_id, "quantity": 2},
        headers=headers
    )

    assert booking.status_code == 201

    with closing(get_connection()) as connection:
        connection.execute(
            "UPDATE users SET role = ? WHERE email = ?",
            ("admin", "hari@example.com")
        )
        connection.commit()

    response = client.delete(
        f"/api/events/{event_id}",
        headers=headers
    )

    assert response.status_code == 409

    events = client.get("/api/events").json()
    assert len(events) == 1
    assert events[0]["available_tickets"] == 8
