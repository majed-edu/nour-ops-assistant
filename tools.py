"""
tools.py

هذا الملف يحتوي على الأدوات التي يستطيع الـ AI طلب استخدامها.

الأدوات الحالية:

1. get_order_status
   لمعرفة حالة طلب معين.

2. check_inventory
   لمعرفة سعر ومخزون منتج معين.

3. execute_sql
   لتنفيذ استعلامات SELECT على قاعدة البيانات.

4. analyze_inventory
   لتحليل بيانات المخزون باستخدام Python.
"""


import sqlite3

from analytics import analyze_inventory


# ============================================================
# إعدادات قاعدة البيانات
# ============================================================

DB_PATH = "store.db"


# ============================================================
# Tool 1: حالة الطلب
# ============================================================

def get_order_status(order_id: str) -> dict:
    """
    ترجع معلومات طلب معين من قاعدة البيانات.
    """

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.execute(
        """
        SELECT customer_name, status, delivery_date, branch
        FROM orders
        WHERE id = ?
        """,
        (order_id,),
    )

    row = cursor.fetchone()

    conn.close()

    if row is None:
        return {
            "error": f"لا يوجد طلب برقم {order_id}"
        }

    return {
        "customer_name": row[0],
        "status": row[1],
        "delivery_date": row[2],
        "branch": row[3],
    }


# ============================================================
# Tool 2: معلومات المنتج والمخزون
# ============================================================

def check_inventory(product_name: str) -> dict:
    """
    تبحث عن منتج معين وترجع سعره وكمية المخزون.
    """

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.execute(
        """
        SELECT name, price, stock
        FROM products
        WHERE name = ?
        """,
        (product_name,),
    )

    row = cursor.fetchone()

    conn.close()

    if row is None:
        return {
            "error": f"المنتج غير موجود: {product_name}"
        }

    return {
        "product_name": row[0],
        "price": row[1],
        "stock": row[2],
    }


# ============================================================
# Tool 3: تنفيذ SQL
# ============================================================

def execute_sql(query: str) -> list | dict:
    """
    تنفذ استعلام SELECT فقط على قاعدة البيانات.

    هذه الأداة تسمح للـ AI بطرح أسئلة أكثر مرونة
    على قاعدة البيانات.
    """

    # حماية أساسية:
    # نسمح فقط باستعلامات SELECT.
    if not query.strip().lower().startswith("select"):
        return {
            "error": "يسمح فقط باستخدام SELECT."
        }

    try:
        conn = sqlite3.connect(DB_PATH)

        # جعل النتائج ترجع على شكل dictionaries
        conn.row_factory = sqlite3.Row

        cursor = conn.execute(query)

        rows = cursor.fetchall()

        conn.close()

        return [
            dict(row)
            for row in rows
        ]

    except Exception as error:

        return {
            "error": str(error)
        }


# ============================================================
# Tool 4: تحليل المخزون
# ============================================================

def analyze_inventory_tool() -> dict:
    """
    تجلب جميع المنتجات من قاعدة البيانات،
    ثم ترسلها إلى analytics.py لتحليل المخزون.

    لا تستقبل أي arguments.
    """

    products = execute_sql(
        """
        SELECT name, stock
        FROM products
        """
    )

    # إذا حدث خطأ أثناء جلب البيانات
    if isinstance(products, dict) and "error" in products:
        return products

    # إرسال البيانات الحقيقية إلى analytics.py
    return analyze_inventory(products)


# ============================================================
# تعريف الأدوات التي نرسلها إلى الـ AI
# ============================================================

TOOL_DEFINITIONS = [

    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "يرجع حالة الطلب واسم العميل "
                "وتاريخ التسليم المتوقع والفرع."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "رقم الطلب."
                    }
                },
                "required": ["order_id"],
            },
        },
    },

    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": (
                "يرجع سعر ومخزون منتج معين."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "اسم المنتج."
                    }
                },
                "required": ["product_name"],
            },
        },
    },

    {
        "type": "function",
        "function": {
            "name": "execute_sql",
            "description": (
                "تنفيذ استعلام SELECT على قاعدة بيانات المتجر "
                "للحصول على بيانات حقيقية."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": (
                            "استعلام SQL من نوع SELECT فقط."
                        ),
                    }
                },
                "required": ["query"],
            },
        },
    },

    {
    "type": "function",
    "function": {
        "name": "analyze_inventory",
        "description": (
            "يحلل مخزون جميع المنتجات الموجودة في قاعدة البيانات. "
            "يرجع جميع المنتجات، إجمالي عدد المنتجات، "
            "والمنتجات التي مخزونها أقل من 10. "
            "لا تحتاج هذه الأداة إلى أي معاملات."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
   },
]


# ============================================================
# ربط أسماء الأدوات بالدوال الحقيقية
# ============================================================

TOOL_FUNCTIONS = {

    "get_order_status": get_order_status,

    "check_inventory": check_inventory,

    "execute_sql": execute_sql,

    "analyze_inventory": analyze_inventory_tool,
}


# ============================================================
# اختبار الأدوات
# ============================================================

if __name__ == "__main__":

    print("اختبار get_order_status:")
    print(get_order_status("4521"))

    print("\nاختبار check_inventory:")
    print(check_inventory("iPad"))

    print("\nاختبار execute_sql:")
    print(
        execute_sql(
            "SELECT name, stock FROM products"
        )
    )

    print("\nاختبار analyze_inventory:")
    print(analyze_inventory_tool())