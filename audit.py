import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from config import AUDIT_LOG_PATH


log_path = Path(AUDIT_LOG_PATH)

log_path.parent.mkdir(
    parents=True,
    exist_ok=True,
)


logger = logging.getLogger("nour_ops_audit")

logger.setLevel(logging.INFO)

if not logger.handlers:
    handler = logging.FileHandler(
        log_path,
        encoding="utf-8",
    )

    formatter = logging.Formatter(
        "%(message)s"
    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)


def audit(
    action: str,
    *,
    user: str = "unknown",
    role: str = "unknown",
    details: dict | None = None,
    success: bool = True,
    error: str | None = None,
):
    event = {
        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "user": user,

        "role": role,

        "action": action,

        "success": success,

        "details": details or {},
    }

    if error:
        event["error"] = error

    logger.info(
        json.dumps(
            event,
            ensure_ascii=False,
        )
    )