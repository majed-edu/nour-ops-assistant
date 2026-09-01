import json
import logging

from mcp.server.mcpserver import MCPServer

from database import (
    get_connection,
    fetch_one,
    fetch_all,
    execute_write,
)

from database_schema import (
    schema_as_text,
)

from permissions import (
    require_read,
    require_write,
)

from sql_security import (
    validate_select_query,
)

from audit import audit

from config import (
    LOW_STOCK_THRESHOLD,
    AUDIT_LOG,
)


logging.basicConfig(
    filename=AUDIT_LOG,
    level=logging.INFO,
    format="%(asctime)s | %(message)s",
)


mcp = MCPServer(
    name="Nour Ops Assistant"
)


# ============================================================
# READ TOOLS
# ============================================================

@mcp.tool()
def get_order_status(
    order_id: str,
    role: str = "readonly",
    user: str = "unknown",
) -> dict:

    try:

        require_read(role)

        result = fetch_one(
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
        )

        if result is None:

            result = {
                "error": (
                    f"لا يوجد طلب برقم {order_id}"
                )
            }

        audit(
            user,
            role,
            "GET_ORDER_STATUS",
            {
                "order_id": order_id
            },
            success=True,
        )

        return result

    except Exception as error:

        audit(
            user,
            role,
            "GET_ORDER_STATUS",
            {
                "order_id": order_id
            },
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }


@mcp.tool()
def check_inventory(
    product_name: str,
    role: str = "readonly",
    user: str = "unknown",
) -> dict:

    try:

        require_read(role)

        result = fetch_one(
            """
            SELECT
                name,
                price,
                stock
            FROM products
            WHERE name = ?
            """,
            (product_name,),
        )

        if result is None:

            result = {
                "error": (
                    f"المنتج غير موجود: "
                    f"{product_name}"
                )
            }

        else:

            result = {
                "product_name": result["name"],
                "price": result["price"],
                "stock": result["stock"],
            }

        audit(
            user,
            role,
            "CHECK_INVENTORY",
            {
                "product_name": product_name
            },
            success=True,
        )

        return result

    except Exception as error:

        audit(
            user,
            role,
            "CHECK_INVENTORY",
            {
                "product_name": product_name
            },
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }


@mcp.tool()
def get_schema(
    role: str = "readonly",
    user: str = "unknown",
) -> dict:

    try:

        require_read(role)

        schema = schema_as_text()

        audit(
            user,
            role,
            "GET_SCHEMA",
            {},
            success=True,
        )

        return {
            "schema": schema
        }

    except Exception as error:

        audit(
            user,
            role,
            "GET_SCHEMA",
            {},
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }


@mcp.tool()
def execute_sql(
    query: str,
    role: str = "readonly",
    user: str = "unknown",
) -> dict:

    try:

        require_read(role)

        safe_query = validate_select_query(
            query
        )

        rows = fetch_all(
            safe_query
        )

        audit(
            user,
            role,
            "EXECUTE_SQL",
            {
                "query": safe_query,
                "rows": len(rows),
            },
            success=True,
        )

        return {
            "result": rows
        }

    except Exception as error:

        audit(
            user,
            role,
            "EXECUTE_SQL",
            {
                "query": query
            },
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }


@mcp.tool()
def analyze_inventory(
    role: str = "readonly",
    user: str = "unknown",
) -> dict:

    try:

        require_read(role)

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
                SELECT COALESCE(
                    SUM(stock), 0
                ) AS total
                FROM products
                """
            ).fetchone()["total"]

            average_stock = conn.execute(
                """
                SELECT COALESCE(
                    AVG(stock), 0
                ) AS average
                FROM products
                """
            ).fetchone()["average"]

            low_stock = conn.execute(
                f"""
                SELECT name, stock
                FROM products
                WHERE stock < ?
                ORDER BY stock ASC
                """,
                (LOW_STOCK_THRESHOLD,),
            ).fetchall()

        finally:

            conn.close()

        result = {
            "total_products": total_products,
            "total_stock_units": total_stock,
            "average_stock": round(
                average_stock,
                2,
            ),
            "low_stock_count": len(
                low_stock
            ),
            "low_stock_products": [
                dict(row)
                for row in low_stock
            ],
        }

        audit(
            user,
            role,
            "ANALYZE_INVENTORY",
            result,
            success=True,
        )

        return result

    except Exception as error:

        audit(
            user,
            role,
            "ANALYZE_INVENTORY",
            {},
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }


# ============================================================
# WRITE TOOLS
# ============================================================

@mcp.tool()
def update_inventory(
    product_name: str,
    quantity: int,
    confirmed: bool = False,
    role: str = "readonly",
    user: str = "unknown",
) -> dict:

    try:

        require_write(role)

        if quantity <= 0:

            return {
                "error": (
                    "الكمية يجب أن تكون أكبر من صفر."
                )
            }

        row = fetch_one(
            """
            SELECT name, stock
            FROM products
            WHERE name = ?
            """,
            (product_name,),
        )

        if row is None:

            return {
                "error": (
                    f"المنتج غير موجود: "
                    f"{product_name}"
                )
            }

        old_stock = row["stock"]

        new_stock = (
            old_stock + quantity
        )

        # ----------------------------------------------------
        # Confirmation
        # ----------------------------------------------------

        if not confirmed:

            return {
                "requires_confirmation": True,
                "action": "update_inventory",
                "product_name": product_name,
                "quantity": quantity,
                "old_stock": old_stock,
                "new_stock": new_stock,
                "message": (
                    f"سيتم إضافة {quantity} وحدة "
                    f"إلى {product_name}. "
                    f"المخزون سيصبح {new_stock}."
                ),
            }

        # ----------------------------------------------------
        # تنفيذ
        # ----------------------------------------------------

        execute_write(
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

        result = {
            "product_name": product_name,
            "old_stock": old_stock,
            "added_quantity": quantity,
            "new_stock": new_stock,
            "updated": True,
        }

        audit(
            user,
            role,
            "UPDATE_INVENTORY",
            result,
            success=True,
        )

        return result

    except Exception as error:

        audit(
            user,
            role,
            "UPDATE_INVENTORY",
            {
                "product_name": product_name,
                "quantity": quantity,
            },
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }


@mcp.tool()
def update_order_status(
    order_id: str,
    new_status: str,
    confirmed: bool = False,
    role: str = "readonly",
    user: str = "unknown",
) -> dict:

    allowed_statuses = {
        "جديد",
        "قيد التجهيز",
        "في الطريق",
        "تم التسليم",
        "ملغي",
    }

    try:

        require_write(role)

        if new_status not in allowed_statuses:

            return {
                "error": (
                    f"حالة الطلب غير مسموحة: "
                    f"{new_status}"
                )
            }

        row = fetch_one(
            """
            SELECT id, status
            FROM orders
            WHERE id = ?
            """,
            (order_id,),
        )

        if row is None:

            return {
                "error": (
                    f"لا يوجد طلب برقم "
                    f"{order_id}"
                )
            }

        old_status = row["status"]

        # ----------------------------------------------------
        # Confirmation
        # ----------------------------------------------------

        if not confirmed:

            return {
                "requires_confirmation": True,
                "action": "update_order_status",
                "order_id": order_id,
                "old_status": old_status,
                "new_status": new_status,
                "message": (
                    f"سيتم تغيير حالة الطلب "
                    f"{order_id} من "
                    f"'{old_status}' إلى "
                    f"'{new_status}'."
                ),
            }

        # ----------------------------------------------------
        # تنفيذ
        # ----------------------------------------------------

        execute_write(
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

        result = {
            "order_id": order_id,
            "old_status": old_status,
            "new_status": new_status,
            "updated": True,
        }

        audit(
            user,
            role,
            "UPDATE_ORDER_STATUS",
            result,
            success=True,
        )

        return result

    except Exception as error:

        audit(
            user,
            role,
            "UPDATE_ORDER_STATUS",
            {
                "order_id": order_id,
                "new_status": new_status,
            },
            success=False,
            error=str(error),
        )

        return {
            "error": str(error)
        }


# ============================================================
# START MCP
# ============================================================

if __name__ == "__main__":

    mcp.run()