
import sqlite3
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from contextlib import closing
from app.database import get_connection, init_db
from fastapi import Depends
from app.security import SECRET_KEY, ALGORITHM, require_admin

app = FastAPI()

init_db()


class Event(BaseModel):
    event_code: str = Field(
        default_factory=lambda: uuid4().hex,
        min_length=1
    )
    name: str = Field(min_length=1)
    category: str = Field(default="General", min_length=1)
    location: str = Field(min_length=1)
    date: str = Field(min_length=1)
    price: float = Field(ge=0)
    available_tickets: int = Field(ge=0)


@app.get("/")
def root():
    return {"message": "Event Ticket Booking System API"}


@app.get("/api/events")
def list_events(
    search: str | None = None,
    category: str | None = None
):
    query = "SELECT * FROM events WHERE 1=1"
    parameters = []

    if search:
        query += " AND instr(LOWER(name), LOWER(?)) > 0"
        parameters.append(search)

    if category:
        query += " AND LOWER(category) = LOWER(?)"
        parameters.append(category)

    query += " ORDER BY id"

    with closing(get_connection()) as connection:
        rows = connection.execute(
            query, parameters
        ).fetchall()

        return [dict(row) for row in rows]


@app.post("/api/events", status_code=201,
          dependencies=[Depends(require_admin)])
def create_event(event: Event):
    with closing(get_connection()) as connection:
        try:
            cursor = connection.execute(
                """
                INSERT INTO events
                (event_code, name, category, location,
                 date, price, available_tickets)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_code,
                    event.name,
                    event.category,
                    event.location,
                    event.date,
                    event.price,
                    event.available_tickets
                )
            )

            connection.commit()

        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=409,
                detail="Event code already exists"
            )

        return {
            "id": cursor.lastrowid,
            **event.model_dump()
        }

@app.put("/api/events/{event_id}",
         dependencies=[Depends(require_admin)])
def update_event(event_id: int, event: Event):
    with closing(get_connection()) as connection:
        try:
            cursor = connection.execute(
                """
                UPDATE events
                SET event_code = ?, name = ?,
                    category = ?, location = ?,
                    date = ?, price = ?,
                    available_tickets = ?
                WHERE id = ?
                """,
                (
                    event.event_code,
                    event.name,
                    event.category,
                    event.location,
                    event.date,
                    event.price,
                    event.available_tickets,
                    event_id
                )
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Event not found"
                )

            connection.commit()

        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=409,
                detail="Event code already exists"
            )

        return {
            "id": event_id,
            **event.model_dump()
        }



@app.delete(
    "/api/events/{event_id}",
    status_code=204,
    dependencies=[Depends(require_admin)]
)
def delete_event(event_id: int):
    with closing(get_connection()) as connection:
        try:
            cursor = connection.execute(
                "DELETE FROM events WHERE id = ?",
                (event_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Event not found"
                )

            connection.commit()

        except sqlite3.IntegrityError:
            connection.rollback()

            raise HTTPException(
                status_code=409,
                detail="Cannot delete event with existing bookings"
            )


from pydantic import EmailStr
from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()


class UserRegister(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


@app.post("/api/auth/register", status_code=201)
def register_user(user: UserRegister):
    email = user.email.lower()
    hashed_password = password_hasher.hash(user.password)

    with closing(get_connection()) as connection:
        try:
            cursor = connection.execute(
                """
                INSERT INTO users
                (name, email, password_hash, role)
                VALUES (?, ?, ?, ?)
                """,
                (
                    user.name,
                    email,
                    hashed_password,
                    "user"
                )
            )

            connection.commit()

        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        return {
            "id": cursor.lastrowid,
            "name": user.name,
            "email": email,
            "role": "user"
        }

import jwt
import os
import secrets
from datetime import datetime, timedelta, timezone


ACCESS_TOKEN_EXPIRE_MINUTES = 60


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


def create_access_token(user_id: int):
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(
            minutes=ACCESS_TOKEN_EXPIRE_MINUTES
        )
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


@app.post("/api/auth/login")
def login_user(user: UserLogin):
    with closing(get_connection()) as connection:
        account = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (user.email.lower(),)
        ).fetchone()

    if account is None or not password_hasher.verify(
        user.password,
        account["password_hash"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(account["id"])

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

from app.security import get_current_user


class Booking(BaseModel):
    event_id: int = Field(gt=0)
    quantity: int = Field(gt=0)


@app.post("/api/bookings", status_code=201)
def book_tickets(
    booking: Booking,
    user=Depends(get_current_user)
):
    with closing(get_connection()) as connection:
        connection.execute("BEGIN IMMEDIATE")

        event = connection.execute(
            "SELECT * FROM events WHERE id = ?",
            (booking.event_id,)
        ).fetchone()

        if event is None:
            raise HTTPException(
                status_code=404,
                detail="Event not found"
            )

        if booking.quantity > event["available_tickets"]:
            raise HTTPException(
                status_code=400,
                detail="Not enough tickets available"
            )

        total_price = round(
            event["price"] * booking.quantity, 2
        )

        connection.execute(
            """
            UPDATE events
            SET available_tickets = available_tickets - ?
            WHERE id = ?
            """,
            (booking.quantity, booking.event_id)
        )

        cursor = connection.execute(
            """
            INSERT INTO bookings
            (user_id, event_id, quantity, total_price)
            VALUES (?, ?, ?, ?)
            """,
            (
                user["id"],
                booking.event_id,
                booking.quantity,
                total_price
            )
        )

        connection.commit()

        return {
            "id": cursor.lastrowid,
            "user_id": user["id"],
            "event_id": booking.event_id,
            "quantity": booking.quantity,
            "total_price": total_price,
            "message": "Booking successful"
        }

@app.get("/api/bookings")
def get_booking_history(
    user=Depends(get_current_user)
):
    with closing(get_connection()) as connection:
        bookings = connection.execute(
            """
            SELECT
                bookings.id,
                bookings.event_id,
                events.event_code,
                events.name AS event_name,
                events.category,
                events.location,
                events.date,
                bookings.quantity,
                bookings.total_price,
                bookings.booked_at
            FROM bookings
            JOIN events
                ON bookings.event_id = events.id
            WHERE bookings.user_id = ?
            ORDER BY bookings.id DESC
            """,
            (user["id"],)
        ).fetchall()

        return [dict(booking) for booking in bookings]
    

@app.get("/api/auth/me")
def get_user_profile(user=Depends(get_current_user)):
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"]
    }
