
import sqlite3
import jwt

from uuid import uuid4
from datetime import datetime, timedelta, timezone
from contextlib import closing

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field, EmailStr
from pwdlib import PasswordHash

from app.database import get_connection, init_db
from app.security import (
    SECRET_KEY,
    ALGORITHM,
    require_admin,
    get_current_user
)

app = FastAPI()

init_db()

password_hasher = PasswordHash.recommended()

ACCESS_TOKEN_EXPIRE_MINUTES = 60

IST = timezone(timedelta(hours=5, minutes=30))


class Event(BaseModel):
    event_code: str = Field(
        default_factory=lambda: uuid4().hex,
        min_length=1
    )
    name: str = Field(min_length=1)
    category: str = Field(default="General", min_length=1)
    location: str = Field(min_length=1)
    date: str = Field(min_length=1)
    time: str = Field(
        default="09:00",
        pattern=r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$"
    )
    price: float = Field(ge=0)
    available_tickets: int = Field(ge=0)


@app.get("/")
def root():
    return {"message": "Event Ticket Booking System API"}


@app.get(
    "/api/events",
    dependencies=[Depends(get_current_user)]
)
def list_events(
    search: str | None = None,
    category: str | None = None
):
    
    current_time = datetime.now(IST).strftime(
        "%Y-%m-%d %H:%M"
    )

    query = """
        SELECT * FROM events
        WHERE datetime(date || ' ' || time) > datetime(?)
    """

    parameters = [current_time]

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


@app.post(
    "/api/events",
    status_code=201,
    dependencies=[Depends(require_admin)]
)
def create_event(event: Event):
    with closing(get_connection()) as connection:
        try:
            cursor = connection.execute(
                """
                INSERT INTO events
                (event_code, name, category, location,
                 date, time, price, available_tickets)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.event_code,
                    event.name,
                    event.category,
                    event.location,
                    event.date,
                    event.time,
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


@app.put(
    "/api/events/{event_id}",
    dependencies=[Depends(require_admin)]
)
def update_event(event_id: int, event: Event):
    with closing(get_connection()) as connection:
        try:
            cursor = connection.execute(
                """
                UPDATE events
                SET event_code = ?, name = ?,
                    category = ?, location = ?,
                    date = ?, time = ?, price = ?,
                    available_tickets = ?
                WHERE id = ?
                """,
                (
                    event.event_code,
                    event.name,
                    event.category,
                    event.location,
                    event.date,
                    event.time,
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


class UserRegister(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    password: str = Field(
        min_length=8,
        max_length=128
    )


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


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=1,
        max_length=128
    )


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


class Booking(BaseModel):
    event_id: int = Field(gt=0, strict=True)
    quantity: int = Field(gt=0, strict=True)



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

        try:
            event_start = datetime.strptime(
                f"{event['date']} {event['time']}",
                "%Y-%m-%d %H:%M"
            ).replace(tzinfo=IST)

        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid event date or time"
            )

        if event_start <= datetime.now(IST):
            raise HTTPException(
                status_code=400,
                detail="Cannot book an event that has already started"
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
            (
                booking.quantity,
                booking.event_id
            )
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
def get_booking_history(user=Depends(get_current_user)):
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
                events.time,
                bookings.quantity,
                bookings.total_price,
                bookings.booked_at,
                bookings.status
            FROM bookings
            JOIN events
                ON bookings.event_id = events.id
            WHERE bookings.user_id = ?
            ORDER BY bookings.id DESC
            """,
            (user["id"],)
        ).fetchall()

        return [
            dict(booking) for booking in bookings
        ]


@app.get("/api/auth/me")
def get_user_profile(
    user=Depends(get_current_user)
):
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "role": user["role"]
    }

@app.get(
    "/api/admin/events",
    dependencies=[Depends(require_admin)]
)
def list_admin_events():
    with closing(get_connection()) as connection:
        rows = connection.execute(
            "SELECT * FROM events ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]

from datetime import date as CalendarDate
from fastapi import Query


@app.get(
    "/api/events/search",
    dependencies=[Depends(get_current_user)]
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    start_date: CalendarDate | None = None,
    end_date: CalendarDate | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0)
):
    if (
        min_price is not None
        and max_price is not None
        and min_price > max_price
    ):
        raise HTTPException(
            status_code=422,
            detail="Minimum price cannot exceed maximum price"
        )

    if (
        start_date is not None
        and end_date is not None
        and start_date > end_date
    ):
        raise HTTPException(
            status_code=422,
            detail="Start date cannot be after end date"
        )

    current_time = datetime.now(IST).strftime(
        "%Y-%m-%d %H:%M"
    )

    query = """
        SELECT * FROM events
        WHERE datetime(date || ' ' || time) > datetime(?)
    """

    parameters = [current_time]

    if name and name.strip():
        query += " AND instr(LOWER(name), LOWER(?)) > 0"
        parameters.append(name.strip())

    if venue and venue.strip():
        query += " AND instr(LOWER(location), LOWER(?)) > 0"
        parameters.append(venue.strip())

    if category and category.strip():
        query += " AND LOWER(category) = LOWER(?)"
        parameters.append(category.strip())

    if start_date is not None:
        query += " AND date >= ?"
        parameters.append(start_date.isoformat())

    if end_date is not None:
        query += " AND date <= ?"
        parameters.append(end_date.isoformat())

    if min_price is not None:
        query += " AND price >= ?"
        parameters.append(min_price)

    if max_price is not None:
        query += " AND price <= ?"
        parameters.append(max_price)

    query += " ORDER BY date, time, id"

    with closing(get_connection()) as connection:
        rows = connection.execute(
            query, parameters
        ).fetchall()

        return [dict(row) for row in rows]

# Required booking API endpoints

class EventBookingRequest(BaseModel):
    tickets: int = Field(gt=0, strict=True)


@app.post("/api/events/{event_id}/book", status_code=201)
def book_event(
    event_id: int,
    request: EventBookingRequest,
    user=Depends(get_current_user)
):
    if event_id <= 0:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    booking = Booking(
        event_id=event_id,
        quantity=request.tickets
    )

    return book_tickets(booking, user)


@app.get("/api/bookings/me")
def my_bookings(user=Depends(get_current_user)):
    return get_booking_history(user)


# Administrator add seats functionality

class AddSeatsRequest(BaseModel):
    seats: int = Field(gt=0, strict=True)


@app.post(
    "/api/events/{event_id}/add-seats",
    dependencies=[Depends(require_admin)]
)
def add_event_seats(
    event_id: int,
    request: AddSeatsRequest
):
    with closing(get_connection()) as connection:
        connection.execute("BEGIN IMMEDIATE")

        cursor = connection.execute(
            """
            UPDATE events
            SET available_tickets = available_tickets + ?
            WHERE id = ?
            """,
            (request.seats, event_id)
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Event not found"
            )

        event = connection.execute(
            "SELECT * FROM events WHERE id = ?",
            (event_id,)
        ).fetchone()

        connection.commit()

        return {
            **dict(event),
            "seats_added": request.seats,
            "message": "Seats added successfully"
        }

# Booking cancellation

@app.post("/api/bookings/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    user=Depends(get_current_user)
):
    with closing(get_connection()) as connection:
        connection.execute("BEGIN IMMEDIATE")

        booking = connection.execute(
            """
            SELECT
                bookings.*,
                events.date,
                events.time
            FROM bookings
            JOIN events
                ON bookings.event_id = events.id
            WHERE bookings.id = ?
            """,
            (booking_id,)
        ).fetchone()

        if booking is None:
            raise HTTPException(
                status_code=404,
                detail="Booking not found"
            )

        if booking["user_id"] != user["id"]:
            raise HTTPException(
                status_code=403,
                detail="You can only cancel your own bookings"
            )

        if booking["status"] == "cancelled":
            raise HTTPException(
                status_code=400,
                detail="Booking is already cancelled"
            )

        try:
            event_start = datetime.strptime(
                f"{booking['date']} {booking['time']}",
                "%Y-%m-%d %H:%M"
            ).replace(tzinfo=IST)

        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid event date or time"
            )

        if event_start <= datetime.now(IST):
            raise HTTPException(
                status_code=400,
                detail="Cannot cancel after the event starts"
            )

        connection.execute(
            """
            UPDATE bookings
            SET status = 'cancelled'
            WHERE id = ?
            """,
            (booking_id,)
        )

        connection.execute(
            """
            UPDATE events
            SET available_tickets = available_tickets + ?
            WHERE id = ?
            """,
            (
                booking["quantity"],
                booking["event_id"]
            )
        )

        connection.commit()

        return {
            "id": booking_id,
            "status": "cancelled",
            "tickets_restored": booking["quantity"],
            "message": "Booking cancelled successfully"
        }