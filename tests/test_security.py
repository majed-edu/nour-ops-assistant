import pytest

from sql_security import (
    validate_select_query,
)


def test_select_allowed():

    query = validate_select_query(
        "SELECT name FROM products"
    )

    assert query.startswith(
        "SELECT"
    )


def test_update_blocked():

    with pytest.raises(
        ValueError
    ):

        validate_select_query(
            "UPDATE products SET stock = 100"
        )


def test_delete_blocked():

    with pytest.raises(
        ValueError
    ):

        validate_select_query(
            "DELETE FROM products"
        )


def test_drop_blocked():

    with pytest.raises(
        ValueError
    ):

        validate_select_query(
            "DROP TABLE products"
        )


def test_multiple_statements_blocked():

    with pytest.raises(
        ValueError
    ):

        validate_select_query(
            "SELECT * FROM products; DELETE FROM products"
        )


def test_limit_added():

    query = validate_select_query(
        "SELECT * FROM products"
    )

    assert "LIMIT" in query.upper()