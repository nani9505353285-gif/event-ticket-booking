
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

def create_event_for_upcoming_test(
    event_code,
    event_date,
    event_time
):
    response = client.post(
        "/api/events",
        json={
            "event_code": event_code,
            "name": "Upcoming Test Event",
            "category": "Music",
            "location": "Hyderabad",
            "date": event_date,
            "time": event_time,
            "price": 500,
            "available_tickets": 100
        }
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_upcoming_events_exclude_past_events():
    from datetime import datetime, timedelta, timezone

    ist = timezone(timedelta(hours=5, minutes=30))

    yesterday = (
        datetime.now(ist) - timedelta(days=1)
    ).date().isoformat()

    tomorrow = (
        datetime.now(ist) + timedelta(days=1)
    ).date().isoformat()

    past_id = create_event_for_upcoming_test(
        "EVT801",
        yesterday,
        "18:00"
    )

    future_id = create_event_for_upcoming_test(
        "EVT802",
        tomorrow,
        "18:00"
    )

    response = client.get("/api/events")

    assert response.status_code == 200

    event_ids = [
        event["id"] for event in response.json()
    ]

    assert past_id not in event_ids
    assert future_id in event_ids


def test_upcoming_events_exclude_started_events():
    from datetime import datetime, timedelta, timezone

    ist = timezone(timedelta(hours=5, minutes=30))

    started_at = datetime.now(ist) - timedelta(minutes=5)

    event_id = create_event_for_upcoming_test(
        "EVT803",
        started_at.date().isoformat(),
        started_at.strftime("%H:%M")
    )

    response = client.get("/api/events")

    assert response.status_code == 200

    event_ids = [
        event["id"] for event in response.json()
    ]

    assert event_id not in event_ids


def test_upcoming_events_include_future_events():
    from datetime import datetime, timedelta, timezone

    ist = timezone(timedelta(hours=5, minutes=30))

    future_time = datetime.now(ist) + timedelta(hours=2)

    event_id = create_event_for_upcoming_test(
        "EVT804",
        future_time.date().isoformat(),
        future_time.strftime("%H:%M")
    )

    response = client.get("/api/events")

    assert response.status_code == 200

    event_ids = [
        event["id"] for event in response.json()
    ]

    assert event_id in event_ids

def test_admin_can_view_past_and_future_events():
    from datetime import datetime, timedelta, timezone

    ist = timezone(timedelta(hours=5, minutes=30))

    yesterday = (
        datetime.now(ist) - timedelta(days=1)
    ).date().isoformat()

    tomorrow = (
        datetime.now(ist) + timedelta(days=1)
    ).date().isoformat()

    past_id = create_event_for_upcoming_test(
        "EVT811",
        yesterday,
        "18:00"
    )

    future_id = create_event_for_upcoming_test(
        "EVT812",
        tomorrow,
        "18:00"
    )

    response = client.get("/api/admin/events")

    assert response.status_code == 200

    event_ids = [
        event["id"] for event in response.json()
    ]

    assert past_id in event_ids
    assert future_id in event_ids


def test_admin_event_listing_empty():
    response = client.get("/api/admin/events")

    assert response.status_code == 200
    assert response.json() == []


def test_admin_event_listing_requires_login():
    from app.security import get_current_user

    original_override = app.dependency_overrides.pop(
        get_current_user, None
    )

    try:
        response = client.get("/api/admin/events")

        assert response.status_code == 401

    finally:
        if original_override is not None:
            app.dependency_overrides[
                get_current_user
            ] = original_override


def test_normal_user_cannot_view_admin_events():
    from app.security import get_current_user

    original_override = app.dependency_overrides.get(
        get_current_user
    )

    app.dependency_overrides[get_current_user] = lambda: {
        "id": 1,
        "name": "Normal Customer",
        "email": "customer@example.com",
        "role": "user"
    }

    try:
        response = client.get("/api/admin/events")

        assert response.status_code == 403

    finally:
        if original_override is not None:
            app.dependency_overrides[
                get_current_user
            ] = original_override
        else:
            app.dependency_overrides.pop(
                get_current_user, None
            )

def create_advanced_search_events():
    events = [
        {
            "event_code": "SEARCH001",
            "name": "Music Concert",
            "category": "Music",
            "location": "Hyderabad",
            "date": "2099-02-10",
            "time": "18:00",
            "price": 500,
            "available_tickets": 100
        },
        {
            "event_code": "SEARCH002",
            "name": "Tech Conference",
            "category": "Technology",
            "location": "Bangalore",
            "date": "2099-03-15",
            "time": "10:00",
            "price": 1500,
            "available_tickets": 100
        }
    ]

    for event in events:
        response = client.post("/api/events", json=event)
        assert response.status_code == 201


def test_advanced_search_by_name():
    create_advanced_search_events()

    response = client.get(
        "/api/events/search",
        params={"name": "concert"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_code"] == "SEARCH001"


def test_advanced_search_by_venue():
    create_advanced_search_events()

    response = client.get(
        "/api/events/search",
        params={"venue": "bangalore"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_code"] == "SEARCH002"


def test_advanced_search_by_category():
    create_advanced_search_events()

    response = client.get(
        "/api/events/search",
        params={"category": "music"}
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_code"] == "SEARCH001"


def test_advanced_search_by_date_range():
    create_advanced_search_events()

    response = client.get(
        "/api/events/search",
        params={
            "start_date": "2099-02-01",
            "end_date": "2099-02-28"
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_code"] == "SEARCH001"


def test_advanced_search_by_price_range():
    create_advanced_search_events()

    response = client.get(
        "/api/events/search",
        params={
            "min_price": 1000,
            "max_price": 2000
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_code"] == "SEARCH002"


def test_advanced_search_combined_filters():
    create_advanced_search_events()

    response = client.get(
        "/api/events/search",
        params={
            "name": "music",
            "venue": "hyderabad",
            "category": "Music",
            "min_price": 100,
            "max_price": 1000
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["event_code"] == "SEARCH001"


def test_advanced_search_no_results():
    create_advanced_search_events()

    response = client.get(
        "/api/events/search",
        params={"name": "Nonexistent Event"}
    )

    assert response.status_code == 200
    assert response.json() == []


def test_advanced_search_invalid_price_range():
    response = client.get(
        "/api/events/search",
        params={
            "min_price": 2000,
            "max_price": 100
        }
    )

    assert response.status_code == 422


def test_advanced_search_invalid_date_range():
    response = client.get(
        "/api/events/search",
        params={
            "start_date": "2099-03-01",
            "end_date": "2099-02-01"
        }
    )

    assert response.status_code == 422


def test_advanced_search_excludes_past_events():
    create_advanced_search_events()

    create_event_for_upcoming_test(
        "SEARCH003",
        "2020-01-01",
        "10:00"
    )

    response = client.get("/api/events/search")

    assert response.status_code == 200

    codes = [
        event["event_code"]
        for event in response.json()
    ]

    assert "SEARCH003" not in codes
    assert "SEARCH001" in codes
    assert "SEARCH002" in codes
