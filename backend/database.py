import sqlite3


def get_connection():
    conn = sqlite3.connect("kadambook.db")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS debts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_name TEXT NOT NULL,
            debt_type TEXT NOT NULL,
            amount INTEGER NOT NULL CHECK(amount > 0),
            debt_date TEXT NOT NULL,
            due_date TEXT,
            note TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS repayments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            debt_id INTEGER NOT NULL,
            amount INTEGER NOT NULL CHECK(amount > 0),
            payment_date TEXT NOT NULL,
            FOREIGN KEY (debt_id)
                REFERENCES debts(id)
                ON DELETE CASCADE
        )
    """)

    conn.commit()
    conn.close()