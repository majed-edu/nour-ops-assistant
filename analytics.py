"""
analytics.py

مسؤول عن تحليل بيانات المتجر.

هذا الملف لا يتصل بالـ AI.
Python يقوم بالحسابات والتحليل،
ثم نرسل النتائج الحقيقية إلى الـ AI ليصيغ التقرير.
"""


def analyze_inventory(products: list[dict]) -> dict:
    """
    تحليل كامل للمخزون.

    يرجع:
    - جميع المنتجات
    - عدد المنتجات
    - المنتجات منخفضة المخزون
    - عدد المنتجات منخفضة المخزون
    """

    if not products:
        return {
            "total_products": 0,
            "all_products": [],
            "low_stock_products": [],
            "low_stock_count": 0,
        }

    # تحديد المنتجات التي مخزونها أقل من 10
    low_stock_products = [
        product
        for product in products
        if product["stock"] < 10
    ]

    return {
        "total_products": len(products),

        # نرسل جميع المنتجات حتى يستطيع AI
        # تحليل الصورة الكاملة للمخزون
        "all_products": products,

        "low_stock_products": low_stock_products,

        "low_stock_count": len(low_stock_products),
    }


if __name__ == "__main__":

    sample_products = [
        {"name": "iPhone 15", "stock": 12},
        {"name": "AirPods", "stock": 25},
        {"name": "MacBook Air", "stock": 7},
        {"name": "iPad", "stock": 3},
    ]

    result = analyze_inventory(sample_products)

    print("نتيجة تحليل المخزون:")
    print(result)