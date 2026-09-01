import pytest

from sql_security import (
    validate_select_sql,
)


def test_select_allowed():

    sql = validate_select_sql(
        "SELECT name FROM products"
    )

    assert "SELECT" in sql


def test_update_blocked():

    with pytest.raises(ValueError):
        validate_select_sql(
            "UPDATE products SET stock=100"
        )


def test_delete_blocked():

    with pytest.raises(ValueError):
        validate_select_sql(
            "DELETE FROM products"
        )


def test_drop_blocked():

    with pytest.raises(ValueError):
        validate_select_sql(
            "DROP TABLE products"
        )


def test_insert_blocked():

    with pytest.raises(ValueError):
        validate_select_sql(
            "INSERT INTO products VALUES (1)"
        )


def test_multiple_statements_blocked():

    with pytest.raises(ValueError):
        validate_select_sql(
            "SELECT * FROM products; DELETE FROM products"
        )


def test_limit_added():

    sql = validate_select_sql(
        "SELECT * FROM products"
    )

    assert "LIMIT" in sql


def test_limit_preserved():

    sql = validate_select_sql(
        "SELECT * FROM products LIMIT 10"
    )

    assert sql.endswith(
        "LIMIT 10"
    )


def test_comments_blocked():

    with pytest.raises(ValueError):
        validate_select_sql(
            "SELECT * FROM products -- comment"
        )