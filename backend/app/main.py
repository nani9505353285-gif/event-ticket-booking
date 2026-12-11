
from fastapi import FastAPI
from pydantic import BaseModel
from contextlib import closing
from app.database import get_connection, init_db

app = FastAPI()

init_db()


class Event(BaseModel):
    name: str
    location: str
    date: str
    price: float
    available_tickets: int


@app.get("/")
def root():
    return {"message": "Event Ticket Booking System API"}


@app.get("/api/events")
def list_events():
    with closing(get_connection()) as connection:
        rows = connection.execute(
            "SELECT * FROM events ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]


@app.post("/api/events", status_code=201)
def create_event(event: Event):
    with closing(get_connection()) as connection:
        cursor = connection.execute(
            """
            INSERT INTO events
            (name, location, date, price, available_tickets)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                event.name,
                event.location,
                event.date,
                event.price,
                event.available_tickets
            )
        )

        connection.commit()

        return {
            "id": cursor.lastrowid,
            **event.model_dump()
        }
