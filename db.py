from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).resolve().parent / "holidays.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    init_db(conn)
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS holidays (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            holiday_date TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            country_code TEXT DEFAULT 'RU',
            UNIQUE(holiday_date, title, country_code)
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_holiday_date ON holidays (holiday_date)"
    )
    conn.commit()