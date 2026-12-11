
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

def create_sample_events():
    events = [
        {
            "event_code": "EVT101",
            "name": "Music Concert",
            "category": "Music",
            "location": "Hyderabad",
            "date": "2027-02-20",
            "price": 500,
            "available_tickets": 100
        },
        {
            "event_code": "EVT102",
            "name": "Cricket Match",
            "category": "Sports",
            "location": "Bangalore",
            "date": "2027-02-25",
            "price": 1000,
            "available_tickets": 200
        }
    ]

    for event in events:
        response = client.post("/api/events", json=event)
        assert response.status_code == 201


def test_search_events_by_name():
    create_sample_events()

    response = client.get("/api/events?search=Music")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["name"] == "Music Concert"


def test_filter_events_by_category():
    create_sample_events()

    response = client.get("/api/events?category=Sports")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["category"] == "Sports"


def test_search_no_matching_events():
    create_sample_events()

    response = client.get("/api/events?search=Football")

    assert response.status_code == 200
    assert response.json() == []

def test_update_event():
    create_sample_events()

    event = {
        "event_code": "EVT101",
        "name": "Updated Music Concert",
        "category": "Music",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": 750,
        "available_tickets": 150
    }

    response = client.put("/api/events/1", json=event)

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Music Concert"
    assert response.json()["price"] == 750

    events = client.get("/api/events").json()
    assert events[0]["price"] == 750


def test_delete_event():
    create_sample_events()

    response = client.delete("/api/events/1")

    assert response.status_code == 204

    events = client.get("/api/events").json()
    assert len(events) == 1
    assert events[0]["event_code"] == "EVT102"


def test_update_nonexistent_event():
    event = {
        "event_code": "EVT999",
        "name": "Unknown Event",
        "category": "Music",
        "location": "Hyderabad",
        "date": "2027-02-20",
        "price": 500,
        "available_tickets": 100
    }

    response = client.put("/api/events/999", json=event)

    assert response.status_code == 404


def test_delete_nonexistent_event():
    response = client.delete("/api/events/999")

    assert response.status_code == 404


import pytest
from app.security import get_current_user


@pytest.fixture(autouse=True)
def admin_access():
    app.dependency_overrides[get_current_user] = lambda: {
        "id": 1,
        "name": "Test Admin",
        "email": "admin@example.com",
        "role": "admin"
    }

    yield

    app.dependency_overrides.pop(get_current_user, None)

def test_create_event_with_time():
    event = {
        "event_code": "EVT601",
        "name": "Evening Concert",
        "category": "Music",
        "location": "Hyderabad",
        "date": "2035-02-20",
        "time": "18:30",
        "price": 500,
        "available_tickets": 100
    }

    response = client.post("/api/events", json=event)

    assert response.status_code == 201
    assert response.json()["time"] == "18:30"

    events = client.get("/api/events").json()

    assert events[0]["time"] == "18:30"


def test_create_event_with_invalid_time():
    event = {
        "event_code": "EVT602",
        "name": "Invalid Time Event",
        "category": "Music",
        "location": "Hyderabad",
        "date": "2035-02-20",
        "time": "25:90",
        "price": 500,
        "available_tickets": 100
    }

    response = client.post("/api/events", json=event)

    assert response.status_code == 422
