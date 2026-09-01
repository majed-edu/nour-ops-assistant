"""
mcp_server.py

MCP Server لمشروع Nour Ops Assistant.

الأدوات:
- get_order_status
- check_inventory
- execute_sql
- analyze_inventory
"""

import json
import logging
import sqlite3

from mcp.server.mcpserver import MCPServer


# ============================================================
# إعداد Logging
# ============================================================

logging.basicConfig(
    filename="agent.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)


# ============================================================
# MCP Server
# ============================================================

mcp = MCPServer("Nour Ops Assistant")

DB_PATH = "store.db"


# ============================================================
# Database Helper
# ============================================================

def get_connection():

    conn = sqlite3.connect(DB_PATH)

    conn.row_factory = sqlite3.Row

    return conn


# ============================================================
# Tool: حالة الطلب
# ============================================================

@mcp.tool()
def get_order_status(order_id: str) -> dict:

    logging.info(
        f"Tool=get_order_status | order_id={order_id}"
    )

    conn = get_connection()

    try:

        cursor = conn.execute(
            """
            SELECT customer_name,
                   status,
                   delivery_date,
                   branch
            FROM orders
            WHERE id = ?
            """,
            (order_id,),
        )

        row = cursor.fetchone()

        if row is None:

            return {
                "error": f"لا يوجد طلب برقم {order_id}"
            }

        result = {
            "customer_name": row["customer_name"],
            "status": row["status"],
            "delivery_date": row["delivery_date"],
            "branch": row["branch"],
        }

        logging.info(
            f"Result=get_order_status | result={result}"
        )

        return result

    finally:

        conn.close()


# ============================================================
# Tool: فحص المخزون
# ============================================================

@mcp.tool()
def check_inventory(product_name: str) -> dict:

    logging.info(
        f"Tool=check_inventory | product={product_name}"
    )

    conn = get_connection()

    try:

        cursor = conn.execute(
            """
            SELECT name,
                   price,
                   stock
            FROM products
            WHERE name = ?
            """,
            (product_name,),
        )

        row = cursor.fetchone()

        if row is None:

            return {
                "error": f"المنتج غير موجود: {product_name}"
            }

        result = {
            "product_name": row["name"],
            "price": row["price"],
            "stock": row["stock"],
        }

        logging.info(
            f"Result=check_inventory | result={result}"
        )

        return result

    finally:

        conn.close()


# ============================================================
# Tool: SQL Read Only
# ============================================================

@mcp.tool()
def execute_sql(query: str) -> list | dict:

    logging.info(
        f"Tool=execute_sql | query={query}"
    )

    query = query.strip()

    clean_query = query.rstrip(";").strip()

    # --------------------------------------------------------
    # يجب أن يبدأ بـ SELECT
    # --------------------------------------------------------

    if not clean_query.lower().startswith("select "):

        return {
            "error": "مسموح فقط باستعلامات SELECT."
        }

    # --------------------------------------------------------
    # منع أكثر من Query
    # --------------------------------------------------------

    if ";" in clean_query:

        return {
            "error": "مسموح بتنفيذ استعلام SQL واحد فقط."
        }

    # --------------------------------------------------------
    # كلمات ممنوعة
    # --------------------------------------------------------

    forbidden_keywords = [
        "insert",
        "update",
        "delete",
        "drop",
        "alter",
        "create",
        "replace",
        "truncate",
        "attach",
        "detach",
        "pragma",
    ]

    query_lower = clean_query.lower()

    for keyword in forbidden_keywords:

        if keyword in query_lower:

            return {
                "error": f"عملية SQL غير مسموحة: {keyword}"
            }

    # --------------------------------------------------------
    # تنفيذ Query
    # --------------------------------------------------------

    conn = get_connection()

    try:

        cursor = conn.execute(clean_query)

        rows = cursor.fetchall()

        result = [
            dict(row)
            for row in rows
        ]

        logging.info(
            f"Result=execute_sql | rows={len(result)}"
        )

        return result

    except Exception as error:

        logging.error(
            f"SQL Error={error}"
        )

        return {
            "error": str(error)
        }

    finally:

        conn.close()


# ============================================================
# Tool: تحليل المخزون
# ============================================================

@mcp.tool()
def analyze_inventory() -> dict:

    logging.info(
        "Tool=analyze_inventory"
    )

    conn = get_connection()

    try:

        # ----------------------------------------------------
        # جميع المنتجات
        # ----------------------------------------------------

        cursor = conn.execute(
            """
            SELECT name, stock
            FROM products
            ORDER BY stock ASC
            """
        )

        products = [
            dict(row)
            for row in cursor.fetchall()
        ]

        # ----------------------------------------------------
        # المنتجات منخفضة المخزون
        # ----------------------------------------------------

        low_stock = [
            product
            for product in products
            if product["stock"] < 10
        ]

        # ----------------------------------------------------
        # إحصائيات
        # ----------------------------------------------------

        total_products = len(products)

        total_stock = sum(
            product["stock"]
            for product in products
        )

        average_stock = (
            total_stock / total_products
            if total_products
            else 0
        )

        result = {
            "total_products": total_products,
            "total_stock_units": total_stock,
            "average_stock": round(
                average_stock,
                2
            ),
            "low_stock_count": len(low_stock),
            "low_stock_products": low_stock,
        }

        logging.info(
            f"Result=analyze_inventory | result={result}"
        )

        return result

    finally:

        conn.close()


# ============================================================
# Tool: تحديث حالة الطلب
# ============================================================

@mcp.tool()
def update_order_status(
    order_id: str,
    new_status: str
) -> dict:

    logging.info(
        f"Tool=update_order_status | "
        f"order_id={order_id} | "
        f"new_status={new_status}"
    )

    allowed_statuses = [
        "جديد",
        "قيد التجهيز",
        "في الطريق",
        "تم التسليم",
        "ملغي",
    ]

    if new_status not in allowed_statuses:

        return {
            "error": (
                f"حالة الطلب غير مسموحة: {new_status}"
            )
        }

    conn = get_connection()

    try:

        cursor = conn.execute(
            """
            SELECT id, status
            FROM orders
            WHERE id = ?
            """,
            (order_id,),
        )

        row = cursor.fetchone()

        if row is None:

            return {
                "error": f"لا يوجد طلب برقم {order_id}"
            }

        old_status = row["status"]

        conn.execute(
            """
            UPDATE orders
            SET status = ?
            WHERE id = ?
            """,
            (new_status, order_id),
        )

        conn.commit()

        result = {
            "order_id": order_id,
            "old_status": old_status,
            "new_status": new_status,
            "updated": True,
        }

        logging.info(
            f"Result=update_order_status | "
            f"result={result}"
        )

        return result

    except Exception as error:

        conn.rollback()

        logging.error(
            f"Update order error={error}"
        )

        return {
            "error": str(error)
        }

    finally:

        conn.close()


# ============================================================
# Tool: تحديث المخزون
# ============================================================

@mcp.tool()
def update_inventory(
    product_name: str,
    quantity: int
) -> dict:

    logging.info(
        f"Tool=update_inventory | "
        f"product={product_name} | "
        f"quantity={quantity}"
    )

    if quantity <= 0:

        return {
            "error": "الكمية يجب أن تكون أكبر من صفر."
        }

    conn = get_connection()

    try:

        cursor = conn.execute(
            """
            SELECT name, stock
            FROM products
            WHERE name = ?
            """,
            (product_name,),
        )

        row = cursor.fetchone()

        if row is None:

            return {
                "error": f"المنتج غير موجود: {product_name}"
            }

        old_stock = row["stock"]

        new_stock = old_stock + quantity

        conn.execute(
            """
            UPDATE products
            SET stock = ?
            WHERE name = ?
            """,
            (new_stock, product_name),
        )

        conn.commit()

        result = {
            "product_name": product_name,
            "old_stock": old_stock,
            "added_quantity": quantity,
            "new_stock": new_stock,
            "updated": True,
        }

        logging.info(
            f"Result=update_inventory | "
            f"result={result}"
        )

        return result

    except Exception as error:

        conn.rollback()

        logging.error(
            f"Update inventory error={error}"
        )

        return {
            "error": str(error)
        }

    finally:

        conn.close()

# ============================================================
# تشغيل MCP Server
# ============================================================

if __name__ == "__main__":

    mcp.run()