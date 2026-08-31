"""
database_schema.py

هذا الملف يعرّف هيكل قاعدة البيانات للـ AI.

مهم:
نحن لا نعطي النموذج كل بيانات قاعدة البيانات هنا.
نحن نعطيه فقط:
- أسماء الجداول
- أسماء الأعمدة
- نوع البيانات
- وصف مختصر لكل عمود

وبذلك يستطيع النموذج كتابة SQL صحيح
بدون الحاجة إلى التخمين.
"""

DATABASE_SCHEMA = """
Database: store.db

Table: orders
Description: معلومات طلبات العملاء.

Columns:
- id: رقم الطلب، وهو المفتاح الأساسي.
- customer_name: اسم العميل.
- status: حالة الطلب.
- delivery_date: تاريخ التسليم المتوقع.
- branch: الفرع المسؤول عن الطلب.


Table: products
Description: معلومات المنتجات والمخزون.

Columns:
- id: رقم المنتج، وهو المفتاح الأساسي.
- name: اسم المنتج.
- price: سعر المنتج.
- stock: كمية المنتج الموجودة في المخزون.
"""


def get_database_schema() -> str:
    """
    ترجع Schema قاعدة البيانات كنص
    حتى نتمكن من إرسالها إلى النموذج.
    """

    return DATABASE_SCHEMA


if __name__ == "__main__":
    print(get_database_schema())