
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
