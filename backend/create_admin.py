
from getpass import getpass
from contextlib import closing
from pwdlib import PasswordHash
from pydantic import EmailStr, TypeAdapter
from app.database import get_connection, init_db

init_db()

email = TypeAdapter(EmailStr).validate_python(
    input("Admin email: ").strip()
).lower()

password = getpass("Admin password: ")

if not 8 <= len(password) <= 128:
    raise SystemExit("Password must contain 8-128 characters.")

password_hash = PasswordHash.recommended().hash(password)

with closing(get_connection()) as connection:
    existing = connection.execute(
        "SELECT id FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if existing:
        raise SystemExit("Email already registered.")

    connection.execute(
        """
        INSERT INTO users
        (name, email, password_hash, role)
        VALUES (?, ?, ?, ?)
        """,
        ("Administrator", email, password_hash, "admin")
    )

    connection.commit()

print("Administrator account created successfully!")
