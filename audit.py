import json
import logging
from database import get_connection
from config import AUDIT_LOG


# ============================================================
# إعداد Logging
# ============================================================

logging.basicConfig(
    filename=AUDIT_LOG,
    level=logging.INFO,
    format=(
        "%(asctime)s | "
        "%(levelname)s | "
        "%(message)s"
    ),
)


def audit(
    user,
    role,
    action,
    details,
    success=True,
    error=None,
):

    details_json = json.dumps(
        details,
        ensure_ascii=False,
    )

    # --------------------------------------------------------
    # File log
    # --------------------------------------------------------

    logging.info(
        "USER=%s | ROLE=%s | ACTION=%s | SUCCESS=%s | DETAILS=%s | ERROR=%s",
        user,
        role,
        action,
        success,
        details_json,
        error,
    )

    # --------------------------------------------------------
    # Database audit
    # --------------------------------------------------------

    conn = get_connection()

    try:

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT,
                role TEXT,
                action TEXT,
                details TEXT,
                success INTEGER,
                error TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.execute(
            """
            INSERT INTO audit_logs
            (
                user_name,
                role,
                action,
                details,
                success,
                error
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user,
                role,
                action,
                details_json,
                1 if success else 0,
                error,
            ),
        )

        conn.commit()

    finally:

        conn.close()