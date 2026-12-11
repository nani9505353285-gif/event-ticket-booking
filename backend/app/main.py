
from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Event Ticket Booking System API"}

from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def root():
    return {"message": "Event Ticket Booking System API"}


@app.get("/api/events")
def list_events():
    return []
