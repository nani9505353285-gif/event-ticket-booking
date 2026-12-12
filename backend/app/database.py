
import sqlite3
from pathlib import Path

DATABASE_NAME = (
    Path(__file__).resolve().parent.parent / "events.db"
)


def get_connection():
    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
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
            time TEXT NOT NULL DEFAULT '09:00',
            price REAL NOT NULL,
            available_tickets INTEGER NOT NULL
        )
    """)

    columns = connection.execute(
        "PRAGMA table_info(events)"
    ).fetchall()

    column_names = [
        column["name"] for column in columns
    ]

    if "time" not in column_names:
        connection.execute("""
            ALTER TABLE events
            ADD COLUMN time TEXT NOT NULL DEFAULT '09:00'
        """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user'
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK(quantity > 0),
            total_price REAL NOT NULL,
            booked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            status TEXT NOT NULL DEFAULT 'confirmed'
                CHECK(status IN ('confirmed', 'cancelled')),
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (event_id) REFERENCES events(id)
        )
    """)

    booking_columns = connection.execute(
        "PRAGMA table_info(bookings)"
    ).fetchall()

    booking_column_names = [
        column["name"] for column in booking_columns
    ]

    if "status" not in booking_column_names:
        connection.execute("""
            ALTER TABLE bookings
            ADD COLUMN status TEXT NOT NULL
            DEFAULT 'confirmed'
            CHECK(status IN ('confirmed', 'cancelled'))
        """)

    connection.commit()
    connection.close()
