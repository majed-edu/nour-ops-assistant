import sqlite3
from config import DB_PATH


def get_connection():

    conn = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    conn.row_factory = sqlite3.Row

    return conn


def fetch_one(query, params=()):

    conn = get_connection()

    try:

        row = conn.execute(
            query,
            params
        ).fetchone()

        if row is None:
            return None

        return dict(row)

    finally:

        conn.close()


def fetch_all(query, params=()):

    conn = get_connection()

    try:

        rows = conn.execute(
            query,
            params
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:

        conn.close()


def execute_write(query, params=()):

    conn = get_connection()

    try:

        cursor = conn.execute(
            query,
            params
        )

        conn.commit()

        return {
            "rowcount": cursor.rowcount
        }

    except Exception:

        conn.rollback()

        raise

    finally:

        conn.close()