"""
main.py

نقطة تشغيل البرنامج.

هذا الملف مسؤول فقط عن:
- تشغيل البرنامج.
- استقبال أسئلة المستخدم.
- إرسال السؤال إلى Agent.
- عرض الإجابة.
"""


from agent import run_agent_loop


print("AI Customer Service Agent")
print("اكتب exit للخروج")


while True:

    user_message = input("\nYou: ")

    # إنهاء البرنامج
    if user_message.lower() == "exit":

        print("تم إنهاء البرنامج.")

        break


    try:

        answer = run_agent_loop(user_message)

        print(f"\nAI: {answer}")


    except Exception as error:

        print(f"\nحدث خطأ:\n{error}")