import os
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(os.getenv("AURA_DB", Path(__file__).resolve().parent.parent / "aura.db"))


def query(sql, params=()):
    """Run one statement, commit it and return all rows."""
    with closing(sqlite3.connect(DB_PATH)) as con, con:
        return con.execute(sql, params).fetchall()


def init_db():
    query("""CREATE TABLE IF NOT EXISTS entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        photo BLOB NOT NULL,
        aura TEXT NOT NULL,
        points INTEGER NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
