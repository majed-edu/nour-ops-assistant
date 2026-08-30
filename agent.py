"""
agent.py
هذا هو الكود الحقيقي اللي بيشتغل على جهازك لما تحط مفتاح API الخاص فيك.
هنا فيها "الحلقة الأساسية" (Agentic Loop) - قلب المشروع كله.

عشان تشغّله على جهازك:
    pip install anthropic
    export ANTHROPIC_API_KEY="مفتاحك هنا"
    python agent.py
"""

import anthropic
from tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS

client = anthropic.Anthropic()  # يقرأ المفتاح تلقائيًا من ANTHROPIC_API_KEY


def run_agent_loop(user_message: str) -> str:
    """
    هذي الدالة هي القلب. تستقبل رسالة المستخدم، وتستمر تحاور النموذج
    وتنفذ أي أدوات يطلبها، لين يوصل لرد نهائي (نص عادي بدون طلب أداة).
    """
    messages = [{"role": "user", "content": user_message}]

    while True:
        # 1. نرسل المحادثة كاملة + قائمة الأدوات المتاحة للنموذج
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=1024,
            tools=TOOL_DEFINITIONS,
            messages=messages,
        )

        # نضيف رد النموذج للمحادثة (سواء كان نص أو طلب أداة)
        messages.append({"role": "assistant", "content": response.content})

        # 2. نتحقق: هل النموذج يبي يستخدم أداة، أو عطانا رد نهائي؟
        if response.stop_reason == "tool_use":
            tool_results = []

            for block in response.content:
                if block.type == "tool_use":
                    tool_name = block.name
                    tool_input = block.input

                    print(f"   [النموذج طلب استدعاء: {tool_name}({tool_input})]")

                    # 3. ننفذ الأداة الحقيقية فعليًا (هذا الجزء نحن اللي نتحكم فيه)
                    function_to_call = TOOL_FUNCTIONS[tool_name]
                    result = function_to_call(**tool_input)

                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(result),
                    })

            # 4. نرجع نتيجة الأداة للنموذج عشان يكمل تفكيره
            messages.append({"role": "user", "content": tool_results})
            continue  # نرجع لأول الحلقة، ممكن يطلب أداة ثانية

        else:
            # النموذج خلص وعطانا رد نهائي نصي
            final_text = "".join(
                block.text for block in response.content if block.type == "text"
            )
            return final_text


if __name__ == "__main__":
    question = "وين طلبيتي رقم 4521؟"
    print(f"العميل: {question}")
    answer = run_agent_loop(question)
    print(f"النظام: {answer}")
