from agent import run_agent_loop


print("AI Customer Service Agent")
print("اكتب exit للخروج")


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

        answer = run_agent_loop(
            user_message,
            role="admin",
            user="console_admin",
        )

        print(
            f"\nAI: {answer}"
        )

    except Exception as error:

        print(
            "\nحدث خطأ:"
        )

        print(error)