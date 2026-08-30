"""
mock_demo.py
هذا ملف تعليمي فقط - يحاكي "قرارات النموذج" بشكل مبرمج يدويًا،
عشان نقدر نشغّل ونشوف "آلية الحلقة" فعليًا بدون حاجة لمفتاح API أو إنترنت.

القاعدة والأدوات (tools.py) هنا حقيقية 100%، الشيء الوحيد المحاكى
هو "قرار النموذج" (بدل ما يجي من Claude API، مبرمج يدويًا هنا ليشرح الآلية فقط).
"""

from tools import TOOL_FUNCTIONS


class FakeToolUseBlock:
    """يحاكي شكل الرد اللي يرجعه Claude API لما يطلب استدعاء أداة"""
    def __init__(self, name, input_data, block_id):
        self.type = "tool_use"
        self.name = name
        self.input = input_data
        self.id = block_id


class FakeTextBlock:
    """يحاكي شكل الرد النهائي النصي من Claude API"""
    def __init__(self, text):
        self.type = "text"
        self.text = text


class FakeResponse:
    def __init__(self, stop_reason, content):
        self.stop_reason = stop_reason
        self.content = content


def fake_model_decides(user_message: str, step: int):
    """
    هذي الدالة تحاكي "تفكير" النموذج فقط لغرض التعليم.
    بالكود الحقيقي (agent.py) هذا القرار يجي فعليًا من Claude API،
    مو مبرمج يدويًا زي هنا.
    """
    if step == 1 and "4521" in user_message:
        return FakeResponse(
            stop_reason="tool_use",
            content=[FakeToolUseBlock("get_order_status", {"order_id": "4521"}, "call_1")]
        )
    else:
        return FakeResponse(
            stop_reason="end_turn",
            content=[FakeTextBlock(
                "طلبيتك رقم 4521 (خالد العتيبي) حاليًا في الطريق، "
                "ومتوقع وصولها بتاريخ 2026-09-03 من الفرع الشرقي."
            )]
        )


def run_agent_loop_demo(user_message: str) -> str:
    print(f"العميل: {user_message}\n")
    step = 1

    while True:
        response = fake_model_decides(user_message, step)

        if response.stop_reason == "tool_use":
            for block in response.content:
                print(f"[الخطوة {step}] النموذج قرر يستدعي أداة: {block.name}({block.input})")

                function_to_call = TOOL_FUNCTIONS[block.name]
                result = function_to_call(**block.input)

                print(f"[الخطوة {step}] الكود نفّذ الأداة فعليًا، والنتيجة الحقيقية من قاعدة البيانات: {result}\n")

            step += 1
            continue
        else:
            final_text = response.content[0].text
            print(f"النظام (الرد النهائي): {final_text}")
            return final_text


if __name__ == "__main__":
    run_agent_loop_demo("وين طلبيتي رقم 4521؟")
