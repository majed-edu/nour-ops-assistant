import json
import sqlite3

from mcp.server.mcpserver import MCPServer

from audit import audit
from config import DB_PATH
from permissions import require_write
from sql_security import (
    validate_select_sql,
)


mcp = MCPServer(
    name="Nour Ops Assistant"
)


def get_connection():
    conn = sqlite3.connect(
        DB_PATH
    )

    conn.row_factory = sqlite3.Row

    return conn


@mcp.tool()
def get_order_status(
    order_id: str,
) -> dict:

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT
                customer_name,
                status,
                delivery_date,
                branch
            FROM orders
            WHERE id = ?
            """,
            (order_id,),
        ).fetchone()

        if row is None:
            return {
                "error":
                    f"لا يوجد طلب برقم {order_id}"
            }

        return dict(row)

    finally:
        conn.close()


@mcp.tool()
def check_inventory(
    product_name: str,
) -> dict:

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT
                name,
                price,
                stock
            FROM products
            WHERE name = ?
            """,
            (product_name,),
        ).fetchone()

        if row is None:
            return {
                "error":
                    f"المنتج غير موجود: {product_name}"
            }

        return {
            "product_name": row["name"],
            "price": row["price"],
            "stock": row["stock"],
        }

    finally:
        conn.close()


@mcp.tool()
def get_schema() -> dict:

    conn = get_connection()

    try:
        tables = conn.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        result = {}

        for table in tables:

            table_name = table["name"]

            columns = conn.execute(
                f"""
                PRAGMA table_info(
                    "{table_name}"
                )
                """
            ).fetchall()

            result[table_name] = [
                {
                    "name": column["name"],
                    "type": column["type"],
                    "nullable": not bool(
                        column["notnull"]
                    ),
                }
                for column in columns
            ]

        return result

    finally:
        conn.close()


@mcp.tool()
def execute_sql(
    query: str,
) -> dict:

    try:
        safe_query = validate_select_sql(
            query
        )
    except Exception as error:
        return {
            "error": str(error)
        }

    conn = get_connection()

    try:
        rows = conn.execute(
            safe_query
        ).fetchall()

        return {
            "result": [
                dict(row)
                for row in rows
            ]
        }

    except sqlite3.Error as error:

        return {
            "error":
                f"SQL error: {error}"
        }

    finally:
        conn.close()


@mcp.tool()
def analyze_inventory() -> dict:

    conn = get_connection()

    try:
        total_products = conn.execute(
            """
            SELECT COUNT(*) AS total
            FROM products
            """
        ).fetchone()["total"]

        total_stock = conn.execute(
            """
            SELECT
                COALESCE(
                    SUM(stock),
                    0
                ) AS total
            FROM products
            """
        ).fetchone()["total"]

        average_stock = conn.execute(
            """
            SELECT
                COALESCE(
                    AVG(stock),
                    0
                ) AS average
            FROM products
            """
        ).fetchone()["average"]

        low_stock = conn.execute(
            """
            SELECT name, stock
            FROM products
            WHERE stock < 10
            ORDER BY stock ASC
            """
        ).fetchall()

        return {
            "total_products":
                total_products,

            "total_stock_units":
                total_stock,

            "average_stock":
                round(
                    average_stock,
                    2,
                ),

            "low_stock_count":
                len(low_stock),

            "low_stock_products": [
                dict(row)
                for row in low_stock
            ],
        }

    finally:
        conn.close()


@mcp.tool()
def update_inventory(
    product_name: str,
    quantity: int,
    confirmed: bool = False,
) -> dict:

    if quantity <= 0:
        return {
            "error":
                "الكمية يجب أن تكون أكبر من صفر."
        }

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT name, stock
            FROM products
            WHERE name = ?
            """,
            (product_name,),
        ).fetchone()

        if row is None:
            return {
                "error":
                    f"المنتج غير موجود: {product_name}"
            }

        old_stock = row["stock"]

        new_stock = (
            old_stock + quantity
        )

        if not confirmed:
            return {
                "requires_confirmation": True,
                "action":
                    "update_inventory",
                "product_name":
                    product_name,
                "quantity":
                    quantity,
                "old_stock":
                    old_stock,
                "new_stock":
                    new_stock,
                "message": (
                    f"سيتم إضافة {quantity} "
                    f"وحدة إلى {product_name}. "
                    f"المخزون سيصبح "
                    f"{new_stock}."
                ),
            }

        conn.execute(
            """
            UPDATE products
            SET stock = ?
            WHERE name = ?
            """,
            (
                new_stock,
                product_name,
            ),
        )

        conn.commit()

        result = {
            "product_name":
                product_name,
            "old_stock":
                old_stock,
            "added_quantity":
                quantity,
            "new_stock":
                new_stock,
            "updated":
                True,
        }

        audit(
            "UPDATE_INVENTORY",
            user="mcp",
            role="admin",
            details=result,
            success=True,
        )

        return result

    except Exception as error:

        conn.rollback()

        audit(
            "UPDATE_INVENTORY",
            user="mcp",
            role="admin",
            details={
                "product_name":
                    product_name,
                "quantity":
                    quantity,
            },
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }

    finally:
        conn.close()


@mcp.tool()
def update_order_status(
    order_id: str,
    new_status: str,
    confirmed: bool = False,
) -> dict:

    allowed_statuses = {
        "جديد",
        "قيد التجهيز",
        "في الطريق",
        "تم التسليم",
        "ملغي",
    }

    if new_status not in allowed_statuses:
        return {
            "error":
                f"حالة الطلب غير مسموحة: {new_status}"
        }

    conn = get_connection()

    try:
        row = conn.execute(
            """
            SELECT id, status
            FROM orders
            WHERE id = ?
            """,
            (order_id,),
        ).fetchone()

        if row is None:
            return {
                "error":
                    f"لا يوجد طلب برقم {order_id}"
            }

        old_status = row["status"]

        if not confirmed:
            return {
                "requires_confirmation":
                    True,

                "action":
                    "update_order_status",

                "order_id":
                    order_id,

                "old_status":
                    old_status,

                "new_status":
                    new_status,

                "message": (
                    f"سيتم تغيير حالة الطلب "
                    f"{order_id} من "
                    f"'{old_status}' إلى "
                    f"'{new_status}'."
                ),
            }

        conn.execute(
            """
            UPDATE orders
            SET status = ?
            WHERE id = ?
            """,
            (
                new_status,
                order_id,
            ),
        )

        conn.commit()

        result = {
            "order_id":
                order_id,
            "old_status":
                old_status,
            "new_status":
                new_status,
            "updated":
                True,
        }

        audit(
            "UPDATE_ORDER_STATUS",
            user="mcp",
            role="admin",
            details=result,
            success=True,
        )

        return result

    except Exception as error:

        conn.rollback()

        audit(
            "UPDATE_ORDER_STATUS",
            user="mcp",
            role="admin",
            details={
                "order_id":
                    order_id,
                "new_status":
                    new_status,
            },
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }

    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run()