# """
# database_schema.py

# هذا الملف يعرّف هيكل قاعدة البيانات للـ AI.

# مهم:
# نحن لا نعطي النموذج كل بيانات قاعدة البيانات هنا.
# نحن نعطيه فقط:
# - أسماء الجداول
# - أسماء الأعمدة
# - نوع البيانات
# - وصف مختصر لكل عمود

# وبذلك يستطيع النموذج كتابة SQL صحيح
# بدون الحاجة إلى التخمين.
# """

# DATABASE_SCHEMA = """
# Database: store.db

# Table: orders
# Description: معلومات طلبات العملاء.

# Columns:
# - id: رقم الطلب، وهو المفتاح الأساسي.
# - customer_name: اسم العميل.
# - status: حالة الطلب.
# - delivery_date: تاريخ التسليم المتوقع.
# - branch: الفرع المسؤول عن الطلب.


# Table: products
# Description: معلومات المنتجات والمخزون.

# Columns:
# - id: رقم المنتج، وهو المفتاح الأساسي.
# - name: اسم المنتج.
# - price: سعر المنتج.
# - stock: كمية المنتج الموجودة في المخزون.
# """


# def get_database_schema() -> str:
#     """
#     ترجع Schema قاعدة البيانات كنص
#     حتى نتمكن من إرسالها إلى النموذج.
#     """

#     return DATABASE_SCHEMA


# if __name__ == "__main__":
#     print(get_database_schema())



from database import get_connection


def get_database_schema():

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

        schema = {}

        for table in tables:

            table_name = table["name"]

            columns = conn.execute(
                f'PRAGMA table_info("{table_name}")'
            ).fetchall()

            schema[table_name] = [
                {
                    "name": column["name"],
                    "type": column["type"],
                }
                for column in columns
            ]

        return schema

    finally:

        conn.close()


def schema_as_text():

    schema = get_database_schema()

    lines = []

    for table_name, columns in schema.items():

        lines.append(
            f"TABLE {table_name}"
        )

        for column in columns:

            lines.append(
                f"  - {column['name']} "
                f"({column['type']})"
            )

        lines.append("")

    return "\n".join(lines)