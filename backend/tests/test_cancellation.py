
from contextlib import closing
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app.main import app
from app.database import get_connection
from test_required_endpoints import (
    setup_accounts_and_event,
    get_available_seats
)

client = TestClient(app)


def create_test_booking():
    event_id, admin_headers, user_headers = (
        setup_accounts_and_event()
    )

    response = client.post(
        f"/api/events/{event_id}/book",
        headers=user_headers,
        json={"tickets": 2}
    )

    assert response.status_code == 201

    return (
        event_id,
        response.json()["id"],
        admin_headers,
        user_headers
    )


def test_customer_can_cancel_booking():
    event_id, booking_id, _, user_headers = (
        create_test_booking()
    )

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"


def test_cancellation_restores_seats():
    event_id, booking_id, _, user_headers = (
        create_test_booking()
    )

    assert get_available_seats(event_id) == 98

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200
    assert get_available_seats(event_id) == 100


def test_cannot_cancel_twice():
    event_id, booking_id, _, user_headers = (
        create_test_booking()
    )

    first = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    second = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert first.status_code == 200
    assert second.status_code == 400
    assert get_available_seats(event_id) == 100


def test_other_user_cannot_cancel_booking():
    event_id, booking_id, admin_headers, _ = (
        create_test_booking()
    )

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=admin_headers
    )

    assert response.status_code == 403
    assert get_available_seats(event_id) == 98


def test_cancellation_requires_login():
    _, booking_id, _, _ = create_test_booking()

    response = client.post(
        f"/api/bookings/{booking_id}/cancel"
    )

    assert response.status_code == 401


def test_cancel_missing_booking():
    _, _, _, user_headers = create_test_booking()

    response = client.post(
        "/api/bookings/999999/cancel",
        headers=user_headers
    )

    assert response.status_code == 404


def test_cannot_cancel_started_event():
    event_id, booking_id, _, user_headers = (
        create_test_booking()
    )

    ist = timezone(timedelta(hours=5, minutes=30))
    past = datetime.now(ist) - timedelta(hours=1)

    with closing(get_connection()) as connection:
        connection.execute(
            """
            UPDATE events
            SET date = ?, time = ?
            WHERE id = ?
            """,
            (
                past.strftime("%Y-%m-%d"),
                past.strftime("%H:%M"),
                event_id
            )
        )
        connection.commit()

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 400
    assert get_available_seats(event_id) == 98


def test_new_booking_status_is_confirmed():
    _, _, _, user_headers = create_test_booking()

    response = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert response.status_code == 200
    assert response.json()[0]["status"] == "confirmed"


def test_booking_history_shows_cancelled_status():
    _, booking_id, _, user_headers = (
        create_test_booking()
    )

    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=user_headers
    )

    assert response.status_code == 200

    history = client.get(
        "/api/bookings/me",
        headers=user_headers
    )

    assert history.status_code == 200
    assert history.json()[0]["status"] == "cancelled"
