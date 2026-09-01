from database import (
    fetch_one,
    fetch_all,
)


def test_product_exists():

    product = fetch_one(
        """
        SELECT name, stock
        FROM products
        WHERE name = ?
        """,
        ("iPad",),
    )

    assert product is not None
    assert product["name"] == "iPad"


def test_products_query():

    products = fetch_all(
        """
        SELECT name, stock
        FROM products
        """
    )

    assert isinstance(
        products,
        list
    )

    assert len(products) >= 1