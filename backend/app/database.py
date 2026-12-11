
import sqlite3
from pathlib import Path

DATABASE_NAME = Path(__file__).resolve().parent.parent / "events.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_code TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            date TEXT NOT NULL,
            price REAL NOT NULL,
            available_tickets INTEGER NOT NULL
        )
    """)

    connection.commit()
    connection.close()
