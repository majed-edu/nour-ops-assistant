"""
agent.py

هذا الملف يحتوي على الـ Agent Loop.
"""


import os
import json

from dotenv import load_dotenv
from groq import Groq

from tools import TOOL_DEFINITIONS, TOOL_FUNCTIONS
from database_schema import get_database_schema


load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MODEL = "openai/gpt-oss-20b"


SYSTEM_PROMPT = f"""
أنت مساعد ذكي لمتجر إلكتروني اسمه Nour Ops Assistant.

لديك أدوات تستطيع استخدامها للوصول إلى بيانات المتجر.

استخدم الأدوات عندما تحتاج إلى بيانات حقيقية.

عند استخدام execute_sql:
- استخدم SELECT فقط.
- لا تستخدم INSERT أو UPDATE أو DELETE.
- لا تستخدم DROP أو ALTER أو CREATE.
- لا تخترع بيانات غير موجودة في النتائج.
- استخدم أسماء الجداول والأعمدة الموجودة في Schema فقط.

عند استخدام analyze_inventory:
- لا ترسل أي معاملات.
- استخدم جميع البيانات التي ترجعها الأداة.
- لا تضف أي منتجات من عندك.

استخدم search_policy_docs عندما يسأل العميل عن سياسات الشركة
(الإرجاع، الشحن، الضمان، الاستبدال)، ولا تجاوب على هذي الأسئلة
من معرفتك العامة أبدًا.

ممنوع اختراع أو افتراض أي أرقام أو منتجات أو سياسات غير موجودة
في نتائج الأدوات. إذا كانت معلومة غير متوفرة بالبيانات، قل إنها
غير متوفرة بدل تخمينها.

تذكر: لديك ذاكرة لكل المحادثة الحالية. إذا سأل المستخدم سؤال متابعة،
ارجع لسياق المحادثة السابقة.

هذه هي بنية قاعدة البيانات:

{get_database_schema()}

اكتب الإجابة باللغة العربية وبشكل واضح ومختصر.
"""


def run_agent_loop(user_message: str, history: list | None = None):

    if history is None:
        history = [{"role": "system", "content": SYSTEM_PROMPT}]

    history.append({"role": "user", "content": user_message})

    while True:

        response = client.chat.completions.create(
            model=MODEL,
            messages=history,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
        )

        message = response.choices[0].message
        history.append(message)

        if not message.tool_calls:
            return message.content, history

        for tool_call in message.tool_calls:
            tool_name = tool_call.function.name
            tool_arguments = tool_call.function.arguments

            print(f"\n[Agent] يستخدم الأداة: {tool_name}")
            print(f"[Agent] المعطيات: {tool_arguments}")

            if tool_name not in TOOL_FUNCTIONS:
                result = {"error": f"الأداة غير موجودة: {tool_name}"}
            else:
                try:
                    arguments = json.loads(tool_arguments)
                    if not isinstance(arguments, dict):
                        arguments = {}
                    if tool_name == "analyze_inventory":
                        arguments = {}

                    function_to_call = TOOL_FUNCTIONS[tool_name]
                    result = function_to_call(**arguments)

                except Exception as error:
                    result = {"error": str(error)}

            print(f"[Agent] نتيجة الأداة: {result}")

            history.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result, ensure_ascii=False),
            })