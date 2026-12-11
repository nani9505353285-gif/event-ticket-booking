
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

def test_event_is_saved():
    event = {
        "name": "Cricket Match",
        "location": "Hyderabad",
        "date": "2027-02-15",
        "price": 1000,
        "available_tickets": 200
    }

    created = client.post("/api/events", json=event)
    assert created.status_code == 201

    response = client.get("/api/events")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0] == created.json()

def test_negative_ticket_price():
    event = {
        "name": "Music Concert",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": -500,
        "available_tickets": 100
    }

    response = client.post("/api/events", json=event)
    assert response.status_code == 422


def test_negative_available_tickets():
    event = {
        "name": "Cricket Match",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": 500,
        "available_tickets": -10
    }

    response = client.post("/api/events", json=event)
    assert response.status_code == 422


def test_empty_event_name():
    event = {
        "name": "",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": 500,
        "available_tickets": 100
    }

    response = client.post("/api/events", json=event)
    assert response.status_code == 422

def test_event_code_and_category():
    event = {
        "event_code": "EVT001",
        "name": "Music Concert",
        "category": "Music",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": 500,
        "available_tickets": 100
    }

    response = client.post("/api/events", json=event)

    assert response.status_code == 201
    assert response.json()["event_code"] == "EVT001"
    assert response.json()["category"] == "Music"


def test_duplicate_event_code():
    event = {
        "event_code": "EVT002",
        "name": "Cricket Match",
        "category": "Sports",
        "location": "Hyderabad",
        "date": "2027-02-25",
        "price": 1000,
        "available_tickets": 200
    }

    first = client.post("/api/events", json=event)
    assert first.status_code == 201

    second = client.post("/api/events", json=event)
    assert second.status_code == 409
