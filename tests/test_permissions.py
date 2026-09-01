import pytest

from permissions import (
    can_read,
    can_write,
    require_read,
    require_write,
)


def test_readonly_can_read():

    assert can_read(
        "readonly"
    )


def test_admin_can_read():

    assert can_read(
        "admin"
    )


def test_readonly_cannot_write():

    assert not can_write(
        "readonly"
    )


def test_admin_can_write():

    assert can_write(
        "admin"
    )


def test_readonly_write_blocked():

    with pytest.raises(PermissionError):
        require_write(
            "readonly"
        )


def test_admin_write_allowed():

    require_write(
        "admin"
    )


def test_unknown_role_blocked():

    assert not can_read(
        "unknown"
    )

    assert not can_write(
        "unknown"
    )