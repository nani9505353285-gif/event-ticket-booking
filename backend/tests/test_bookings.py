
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
