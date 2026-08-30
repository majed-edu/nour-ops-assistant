"""
tools.py

هذا الملف يحتوي على "الأدوات" الحقيقية التي يستطيع الـ AI طلب استخدامها.

الفكرة المهمة:
الـ AI لا ينفذ هذه الدوال بنفسه.

الـ AI يقرر:
"أحتاج check_inventory"

ثم agent.py هو الذي يأخذ هذا القرار
وينفذ الدالة الحقيقية الموجودة هنا.

كل دالة هنا تمثل قدرة حقيقية للنظام.
"""

import sqlite3


# مسار قاعدة البيانات
DB_PATH = "store.db"


def get_order_status(order_id: str) -> dict:
    """
    ترجع معلومات طلب معين من قاعدة البيانات.

    المدخل:
        order_id = رقم الطلب

    المخرج:
        معلومات العميل وحالة الطلب وتاريخ التسليم والفرع.
    """

    # فتح اتصال مع قاعدة البيانات
    conn = sqlite3.connect(DB_PATH)

    # تنفيذ استعلام للبحث عن الطلب
    cursor = conn.execute(
        """
        SELECT customer_name, status, delivery_date, branch
        FROM orders
        WHERE id = ?
        """,
        (order_id,)
    )

    # الحصول على أول نتيجة
    row = cursor.fetchone()

    # إغلاق الاتصال بعد الانتهاء
    conn.close()

    # إذا لم نجد الطلب
    if row is None:
        return {
            "error": f"لا يوجد طلب برقم {order_id}"
        }

    # إرجاع البيانات على شكل Dictionary
    return {
        "customer_name": row[0],
        "status": row[1],
        "delivery_date": row[2],
        "branch": row[3],
    }


def check_inventory(product_name: str) -> dict:
    """
    ترجع معلومات منتج من المخزون.

    المدخل:
        product_name = اسم المنتج

    المخرج:
        اسم المنتج والسعر والكمية الموجودة في المخزون.
    """

    # فتح اتصال مع قاعدة البيانات
    conn = sqlite3.connect(DB_PATH)

    # البحث عن المنتج بالاسم
    cursor = conn.execute(
        """
        SELECT name, price, stock
        FROM products
        WHERE name = ?
        """,
        (product_name,)
    )

    # الحصول على النتيجة
    row = cursor.fetchone()

    # إغلاق الاتصال
    conn.close()

    # إذا لم يكن المنتج موجودًا
    if row is None:
        return {
            "error": f"المنتج {product_name} غير موجود"
        }

    # إرجاع بيانات المنتج
    return {
        "product_name": row[0],
        "price": row[1],
        "stock": row[2],
    }


# --------------------------------------------------
# تعريف الأدوات التي سنعطيها للنموذج
# --------------------------------------------------
#
# هذه ليست الدوال نفسها.
#
# هذه المعلومات تخبر النموذج:
#
# ما اسم الأداة؟
# ماذا تفعل؟
# ما البيانات التي تحتاجها؟
#
# وبعد أن يقرر النموذج استخدام إحدى الأدوات،
# agent.py يبحث عن الدالة الحقيقية وينفذها.
#

TOOL_DEFINITIONS = [

    {
        "type": "function",

        "function": {
            "name": "get_order_status",

            "description": (
                "يرجع حالة الطلب واسم العميل "
                "وتاريخ التسليم والفرع "
                "بناءً على رقم الطلب."
            ),

            "parameters": {
                "type": "object",

                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "رقم الطلب"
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
                "يرجع اسم المنتج وسعره "
                "وكمية المخزون الحالية "
                "بناءً على اسم المنتج."
            ),

            "parameters": {
                "type": "object",

                "properties": {
                    "product_name": {
                        "type": "string",
                        "description": "اسم المنتج"
                    }
                },

                "required": ["product_name"]
            }
        }
    }
]


# --------------------------------------------------
# ربط أسماء الأدوات بالدوال الحقيقية
# --------------------------------------------------
#
# النموذج سيرسل اسم الأداة كنص:
#
# "check_inventory"
#
# وهنا نخبر البرنامج:
#
# إذا طلب النموذج check_inventory
# نفّذ الدالة check_inventory().
#

TOOL_FUNCTIONS = {

    "get_order_status": get_order_status,

    "check_inventory": check_inventory,
}


# --------------------------------------------------
# اختبار الأدوات بشكل مستقل
# --------------------------------------------------
#
# هذا الجزء لا يعمل إلا إذا شغّلنا:
#
# python tools.py
#
# وهو مفيد للتأكد أن قاعدة البيانات
# والأدوات تعمل قبل ربطها بالـ AI.
#

if __name__ == "__main__":

    print("اختبار get_order_status:")
    print(get_order_status("4521"))

    print("\nاختبار طلب غير موجود:")
    print(get_order_status("9999"))

    print("\nاختبار check_inventory:")
    print(check_inventory("AirPods"))

    print("\nاختبار منتج غير موجود:")
    print(check_inventory("Galaxy S30"))