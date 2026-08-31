"""
main.py

نقطة تشغيل البرنامج.

هذا الملف مسؤول فقط عن:
- تشغيل البرنامج.
- استقبال أسئلة المستخدم.
- الاحتفاظ بتاريخ المحادثة طول فترة التشغيل (الذاكرة).
- إرسال السؤال إلى Agent.
- عرض الإجابة.
"""

from agent import run_agent_loop


print("AI Customer Service Agent")
print("اكتب exit للخروج")


# تاريخ المحادثة يعيش هنا طول فترة تشغيل البرنامج
# أول مرة يكون None، وبعدها يتحدّث تلقائيًا مع كل سؤال
conversation_history = None


while True:

    user_message = input("\nYou: ")

    # إنهاء البرنامج
    if user_message.lower() == "exit":
        print("تم إنهاء البرنامج.")
        break

    try:
        answer, conversation_history = run_agent_loop(
            user_message,
            conversation_history,
        )

        print(f"\nAI: {answer}")

    except Exception as error:
        print(f"\nحدث خطأ:\n{error}")