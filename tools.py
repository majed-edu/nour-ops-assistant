"""
tools.py

هذا الملف يحتوي على الأدوات الحقيقية التي يستطيع الـ AI طلب استخدامها.

كل Tool هنا عبارة عن دالة Python حقيقية تنفذ عملية فعلية
على قاعدة البيانات أو على النظام.

الـ AI لا ينفذ هذه الدوال بنفسه.
هو فقط يقرر أي Tool يحتاجها، وagent.py هو الذي ينفذها.
"""

import sqlite3

DB_PATH = "store.db"


# ============================================================
# Tool 1: معرفة حالة الطلب
# ============================================================

def get_order_status(order_id: str) -> dict:
    """
    تبحث عن طلب معين في قاعدة البيانات
    وترجع معلوماته.
    """

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.execute(
        """
        SELECT customer_name, status, delivery_date, branch
        FROM orders
        WHERE id = ?
        """,
        (order_id,)
    )

    row = cursor.fetchone()

    conn.close()

    # إذا لم نجد الطلب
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
# Tool 2: معرفة مخزون منتج
# ============================================================

def check_inventory(product_name: str) -> dict:
    """
    تبحث عن منتج معين في جدول products
    وترجع السعر والكمية الموجودة في المخزون.
    """

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.execute(
        """
        SELECT name, price, stock
        FROM products
        WHERE name = ?
        """,
        (product_name,)
    )

    row = cursor.fetchone()

    conn.close()

    # إذا لم نجد المنتج
    if row is None:
        return {
            "error": f"لا يوجد منتج باسم {product_name}"
        }

    return {
        "product_name": row[0],
        "price": row[1],
        "stock": row[2],
    }


# ============================================================
# تعريف الأدوات التي نرسلها إلى النموذج
# ============================================================

TOOL_DEFINITIONS = [

    {
        "type": "function",
        "function": {
            "name": "get_order_status",
            "description": (
                "يرجع حالة الطلب، اسم العميل، "
                "تاريخ التسليم المتوقع، والفرع "
                "بناءً على رقم الطلب."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "رقم الطلب المطلوب الاستعلام عنه"
                    }
                },
                "required": ["order_id"]
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "check_inventory",
            "description": (
                "يبحث عن منتج ويعيد اسمه وسعره "
                "وكمية المخزون الحالية."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "اسم المنتج المطلوب معرفة مخزونه"
                    }
                },
                "required": ["product_name"]
            }
        }
    }

]

# ============================================================
# ربط اسم الـ Tool بالدالة الحقيقية
# ============================================================

TOOL_FUNCTIONS = {

    "get_order_status": get_order_status,

    "check_inventory": check_inventory,

}


# ============================================================
# اختبار الأدوات مباشرة
# ============================================================

if __name__ == "__main__":

    print("اختبار حالة الطلب:")
    print(get_order_status("4521"))

    print("\nاختبار المخزون:")
    print(check_inventory("iPad"))

    print("\nاختبار منتج غير موجود:")
    print(check_inventory("Samsung TV"))