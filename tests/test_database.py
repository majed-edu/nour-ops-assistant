import sqlite3

from config import DB_PATH


def test_product_exists():

    conn = sqlite3.connect(
        DB_PATH
    )

    row = conn.execute(
        """
        SELECT name
        FROM products
        WHERE name = 'iPad'
        """
    ).fetchone()

    conn.close()

    assert row is not None


def test_products_query():

    conn = sqlite3.connect(
        DB_PATH
    )

    rows = conn.execute(
        """
        SELECT name, price, stock
        FROM products
        """
    ).fetchall()

    conn.close()

    assert len(rows) >= 1