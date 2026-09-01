from database_schema import (
    get_database_schema,
)


def test_schema_loaded():

    schema = (
        get_database_schema()
    )

    assert isinstance(
        schema,
        dict
    )


def test_products_table_exists():

    schema = (
        get_database_schema()
    )

    assert "products" in schema


def test_orders_table_exists():

    schema = (
        get_database_schema()
    )

    assert "orders" in schema