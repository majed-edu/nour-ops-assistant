import re
from config import MAX_SQL_ROWS


FORBIDDEN_KEYWORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "REPLACE",
    "TRUNCATE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
]


def validate_select_query(query: str):

    if not isinstance(query, str):

        raise ValueError(
            "SQL يجب أن يكون نصًا."
        )

    query = query.strip()

    if not query:

        raise ValueError(
            "SQL فارغ."
        )

    # --------------------------------------------------------
    # يجب أن يبدأ بـ SELECT
    # --------------------------------------------------------

    if not re.match(
        r"^SELECT\b",
        query,
        re.IGNORECASE,
    ):

        raise ValueError(
            "مسموح باستخدام SELECT فقط."
        )

    # --------------------------------------------------------
    # منع أكثر من Statement
    # --------------------------------------------------------

    cleaned = query.rstrip(";").strip()

    if ";" in cleaned:

        raise ValueError(
            "يسمح باستعلام SQL واحد فقط."
        )

    upper = cleaned.upper()

    # --------------------------------------------------------
    # الكلمات الخطرة
    # --------------------------------------------------------

    for keyword in FORBIDDEN_KEYWORDS:

        if re.search(
            rf"\b{keyword}\b",
            upper,
        ):

            raise ValueError(
                f"عملية SQL غير مسموحة: {keyword}"
            )

    # --------------------------------------------------------
    # منع comments
    # --------------------------------------------------------

    if "--" in query or "/*" in query:

        raise ValueError(
            "تعليقات SQL غير مسموحة."
        )

    # --------------------------------------------------------
    # LIMIT إجباري
    # --------------------------------------------------------

    if not re.search(
        r"\bLIMIT\b",
        upper,
    ):

        query = (
            cleaned
            + f" LIMIT {MAX_SQL_ROWS}"
        )

    return query