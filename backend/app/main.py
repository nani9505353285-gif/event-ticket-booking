
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

events = []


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
    return events


@app.post("/api/events", status_code=201)
def create_event(event: Event):
    new_event = event.model_dump()
    new_event["id"] = len(events) + 1

    events.append(new_event)

    return new_event
