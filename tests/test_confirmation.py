from agent import (
    pending_confirmations,
)


def test_confirmation_storage():

    user = "test_admin"

    pending_confirmations[
        user
    ] = {
        "action":
            "update_inventory",

        "arguments": {
            "product_name":
                "iPad",

            "quantity":
                10,
        },
    }

    assert user in (
        pending_confirmations
    )

    assert (
        pending_confirmations[user][
            "action"
        ]
        == "update_inventory"
    )

    pending_confirmations.pop(
        user
    )