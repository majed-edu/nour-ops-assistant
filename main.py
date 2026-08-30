"""
main.py

نقطة تشغيل البرنامج.

هذا الملف مسؤول فقط عن:
- استقبال سؤال المستخدم.
- إرساله إلى الـ Agent.
- طباعة الإجابة.
- تكرار العملية حتى يكتب المستخدم exit.

منطق الذكاء الاصطناعي موجود في agent.py.
ومنطق الأدوات موجود في tools.py.
"""


from agent import run_agent_loop


def main():

    print("AI Customer Service Agent")
    print("اكتب exit للخروج\n")


    while True:

        # استقبال سؤال المستخدم
        user_message = input("You: ").strip()


        # الخروج من البرنامج
        if user_message.lower() == "exit":

            print("تم إنهاء البرنامج.")

            break


        # تجاهل الإدخال الفارغ
        if not user_message:

            continue


        try:

            # إرسال السؤال إلى الـ Agent
            answer = run_agent_loop(
                user_message
            )

            # عرض الإجابة
            print(f"\nAI: {answer}\n")


        except Exception as error:

            print("\nحدث خطأ:")

            print(error)

            print()


if __name__ == "__main__":

    main()