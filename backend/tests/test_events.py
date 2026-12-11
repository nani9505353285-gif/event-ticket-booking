
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_list_events():
    response = client.get("/api/events")

    assert response.status_code == 200
    assert response.json() == []


def test_create_event():
    event = {
        "name": "Music Concert",
        "location": "Hyderabad",
        "date": "2027-01-20",
        "price": 500,
        "available_tickets": 100
    }

    response = client.post("/api/events", json=event)

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == event["name"]
    assert data["location"] == event["location"]
    assert data["available_tickets"] == 100
    assert "id" in data
