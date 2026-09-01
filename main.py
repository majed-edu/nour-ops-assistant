from agent import run_agent_loop
import traceback


print("AI Customer Service Agent")
print("اكتب exit للخروج")


while True:

    user_message = input("\nYou: ")

    if user_message.lower() == "exit":

        print("تم إنهاء البرنامج.")

        break

    try:

        answer = run_agent_loop(
            user_message
        )

        print(
            f"\nAI: {answer}"
        )

    except Exception:

        print("\nحدث خطأ:")

        traceback.print_exc()