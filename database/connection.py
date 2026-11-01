import sqlite3
from pathlib import Path

# Database configuration
DATABASE_PATH = Path(__file__).resolve().parent / "barbershop.db"


def get_connection():
    """Create and return a database connection."""

    connection = sqlite3.connect(DATABASE_PATH)

    # Enable foreign key constraints
    connection.execute("PRAGMA foreign_keys = ON")

    # Return rows as dictionary-like objects
    connection.row_factory = sqlite3.Row

    return connection
