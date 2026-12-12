
import jwt

from datetime import datetime, timedelta, timezone
from fastapi.testclient import TestClient

from app.main import app, Booking
from app.security import SECRET_KEY, ALGORITHM
from pydantic import ValidationError

import pytest


client = TestClient(app)


def test_invalid_token_is_rejected():
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )

    assert response.status_code == 401


def test_expired_token_is_rejected():
    token = jwt.encode(
        {
            "sub": "1",
            "exp": datetime.now(timezone.utc)
            - timedelta(minutes=5)
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_token_without_expiry_is_rejected():
    token = jwt.encode(
        {"sub": "1"},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401


def test_boolean_booking_quantity_is_rejected():
    with pytest.raises(ValidationError):
        Booking(
            event_id=1,
            quantity=True
        )


def test_float_booking_quantity_is_rejected():
    with pytest.raises(ValidationError):
        Booking(
            event_id=1,
            quantity=2.0
        )


def test_string_booking_quantity_is_rejected():
    with pytest.raises(ValidationError):
        Booking(
            event_id=1,
            quantity="2"
        )


def test_positive_integer_quantity_is_accepted():
    booking = Booking(
        event_id=1,
        quantity=2
    )

    assert booking.quantity == 2

def test_event_listing_requires_authentication():
    response = client.get("/api/events")

    assert response.status_code == 401


def test_event_search_requires_authentication():
    response = client.get("/api/events/search")

    assert response.status_code == 401


def test_event_listing_rejects_invalid_token():
    response = client.get(
        "/api/events",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401


def test_event_search_rejects_invalid_token():
    response = client.get(
        "/api/events/search",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401
