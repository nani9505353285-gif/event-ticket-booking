
import sqlite3
from uuid import uuid4
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from contextlib import closing
from app.database import get_connection, init_db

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


@app.post("/api/events", status_code=201)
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
