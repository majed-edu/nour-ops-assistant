"""
tools.py
هذا الملف فيه "الأدوات" الحقيقية اللي راح نعطيها للنموذج.
كل دالة هنا = قدرة حقيقية يقدر النموذج "يطلبها" (بس هو ما ينفذها، احنا ننفذها).
"""

import sqlite3

DB_PATH = "store.db"


def get_order_status(order_id: str) -> dict:
    """
    يرجع حالة طلب معيّن وتاريخ التسليم المتوقع، من قاعدة بيانات حقيقية.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.execute(
        "SELECT customer_name, status, delivery_date, branch FROM orders WHERE id = ?",
        (order_id,)
    )
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return {"error": f"لا يوجد طلب برقم {order_id}"}

    return {
        "customer_name": row[0],
        "status": row[1],
        "delivery_date": row[2],
        "branch": row[3],
    }


# هذا هو "التعريف" اللي راح نرسله للنموذج، عشان يعرف:
# (1) اسم الأداة  (2) وش تسوي  (3) شنو المدخلات المطلوبة
TOOL_DEFINITIONS = [
    {
        "name": "get_order_status",
        "description": "يرجع حالة الطلب، اسم العميل، تاريخ التسليم المتوقع، والفرع، بناءً على رقم الطلب.",
        "input_schema": {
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
]

# خريطة تربط اسم الأداة (نص) بالدالة الفعلية اللي تنفذها
TOOL_FUNCTIONS = {
    "get_order_status": get_order_status,
}


if __name__ == "__main__":
    # اختبار سريع للتأكد إن الأداة تشتغل لحالها قبل ما ندخلها بالنموذج
    print(get_order_status("4521"))
    print(get_order_status("9999"))
