import sqlite3

from config import DB_PATH


def get_tables():

    conn = sqlite3.connect(
        DB_PATH
    )

    rows = conn.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
        """
    ).fetchall()

    conn.close()

    return {
        row[0]
        for row in rows
    }


def test_schema_loaded():

    tables = get_tables()

    assert len(tables) > 0


def test_products_table_exists():

    assert "products" in get_tables()


def test_orders_table_exists():

    assert "orders" in get_tables()