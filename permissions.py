READ_ROLES = {
    "admin",
    "readonly",
}

WRITE_ROLES = {
    "admin",
}


def can_read(role: str) -> bool:
    return role in READ_ROLES


def can_write(role: str) -> bool:
    return role in WRITE_ROLES


def require_read(role: str):
    if not can_read(role):
        raise PermissionError(
            "لا توجد صلاحية للقراءة."
        )


def require_write(role: str):
    if not can_write(role):
        raise PermissionError(
            "لا توجد صلاحية لتنفيذ عمليات التعديل."
        )