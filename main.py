from agent import (
    run_agent_loop,
    execute_confirmed_action,
)


print("AI Customer Service Agent")
print("الوضع: ADMIN")
print("اكتب exit للخروج")


ROLE = "admin"
USER = "console_admin"

pending_confirmation = None


while True:

    user_message = input(
        "\nYou: "
    ).strip()

    if user_message.lower() == "exit":

        print(
            "تم إنهاء البرنامج."
        )

        break

    if not user_message:

        continue

    try:

        # ========================================================
        # Confirmation
        # ========================================================

        if pending_confirmation:

            answer = (
                user_message
                .lower()
                .strip()
            )

            if answer in {
                "نعم",
                "yes",
                "y",
            }:

                confirmation = (
                    pending_confirmation
                )

                pending_confirmation = None

                print(
                    "\n[Agent] تنفيذ العملية المؤكدة:",
                    confirmation["action"],
                )

                result = (
                    execute_confirmed_action(
                        confirmation["action"],
                        confirmation["arguments"],
                        ROLE,
                        USER,
                    )
                )

                print(
                    "\nAI:",
                    result,
                )

                continue

            if answer in {
                "لا",
                "no",
                "n",
            }:

                pending_confirmation = None

                print(
                    "\nAI: تم إلغاء العملية."
                )

                continue

            pending_confirmation = None

        # ========================================================
        # Agent
        # ========================================================

        result = run_agent_loop(
            user_message,
            role=ROLE,
            user=USER,
        )

        # ========================================================
        # Confirmation requested
        # ========================================================

        if (
            isinstance(result, dict)
            and result.get(
                "requires_confirmation"
            )
        ):

            pending_confirmation = {
                "action":
                    result["action"],
                "arguments":
                    result["arguments"],
            }

            print(
                "\nAI:",
                result["message"],
            )

            print(
                "هل تريد تنفيذ العملية؟ "
                "(نعم / لا)"
            )

        else:

            print(
                "\nAI:",
                result,
            )

    except Exception as error:

        pending_confirmation = None

        print(
            "\nحدث خطأ:"
        )

        print(
            str(error)
        )