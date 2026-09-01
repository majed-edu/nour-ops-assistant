import re

from config import MAX_SQL_ROWS


FORBIDDEN_KEYWORDS = {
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
    "VACUUM",
    "REINDEX",
}


ALLOWED_TABLES = {
    "products",
    "orders",
}


def normalize_sql(query: str) -> str:
    return re.sub(
        r"\s+",
        " ",
        query.strip(),
    )


def validate_select_sql(query: str) -> str:
    if not isinstance(query, str):
        raise ValueError(
            "SQL query يجب أن تكون نصًا."
        )

    query = normalize_sql(query)

    if not query:
        raise ValueError(
            "SQL query فارغة."
        )

    if ";" in query.rstrip(";"):
        raise ValueError(
            "يسمح بتنفيذ استعلام SQL واحد فقط."
        )

    query = query.rstrip(";").strip()

    upper = query.upper()

    if not (
        upper.startswith("SELECT ")
        or upper.startswith("SELECT\n")
        or upper.startswith("WITH ")
    ):
        raise ValueError(
            "يسمح فقط باستعلامات SELECT أو WITH."
        )

    for keyword in FORBIDDEN_KEYWORDS:
        pattern = rf"\b{keyword}\b"

        if re.search(pattern, upper):
            raise ValueError(
                f"SQL operation غير مسموحة: {keyword}"
            )

    if "--" in query:
        raise ValueError(
            "SQL comments غير مسموحة."
        )

    if "/*" in query or "*/" in query:
        raise ValueError(
            "SQL comments غير مسموحة."
        )

    if "sqlite_master" in upper:
        raise ValueError(
            "الوصول المباشر إلى sqlite_master غير مسموح."
        )

    if "pragma" in upper:
        raise ValueError(
            "PRAGMA غير مسموح."
        )

    return add_limit(query)


def add_limit(query: str) -> str:
    upper = query.upper()

    if re.search(
        r"\bLIMIT\s+\d+",
        upper,
    ):
        return query

    return f"{query} LIMIT {MAX_SQL_ROWS}"


def validate_table_name(table: str) -> bool:
    return table in ALLOWED_TABLES