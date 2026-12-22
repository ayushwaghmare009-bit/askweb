"""User accounts in a small local SQLite file."""
import sqlite3
from contextlib import closing
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

DB = Path(__file__).parent / "users.db"


def connect():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init():
    with closing(connect()) as conn, conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS users ("
            "id INTEGER PRIMARY KEY, name TEXT NOT NULL, "
            "email TEXT UNIQUE NOT NULL, password TEXT NOT NULL)"
        )


def create_user(name, email, password):
    """Return True if created, False if the email is already used."""
    try:
        with closing(connect()) as conn, conn:
            conn.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email.lower(), generate_password_hash(password)),
            )
        return True
    except sqlite3.IntegrityError:
        return False


def check_login(email, password):
    """Return the user row if the password is right, else None."""
    with closing(connect()) as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
    return user if user and check_password_hash(user["password"], password) else None