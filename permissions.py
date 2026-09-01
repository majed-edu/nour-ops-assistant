READ_ROLES = {
    "readonly",
    "admin",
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
            "ليس لديك صلاحية قراءة بيانات المتجر."
        )


def require_write(role: str):

    if not can_write(role):

        raise PermissionError(
            "ليس لديك صلاحية تعديل بيانات المتجر."
        )