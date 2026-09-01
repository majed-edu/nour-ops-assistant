"""
agent.py

AI Agent باستخدام:
- Groq
- MCP
- Database Schema
- SQL
- Analytics
"""

import os
import sys
import json
import asyncio

from dotenv import load_dotenv
from groq import Groq

from mcp import Client, StdioServerParameters

from database_schema import get_database_schema


# ============================================================
# Environment
# ============================================================

load_dotenv()


# ============================================================
# Groq
# ============================================================

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


MODEL = "openai/gpt-oss-20b"


# ============================================================
# تحويل MCP Tools إلى Groq Tools
# ============================================================

def convert_mcp_tools_to_groq(mcp_tools):

    tools = []

    for tool in mcp_tools:

        tools.append(
            {
                "type": "function",

                "function": {
                    "name": tool.name,

                    "description": tool.description or "",

                    "parameters": tool.input_schema,
                },
            }
        )

    return tools


# ============================================================
# Agent
# ============================================================

async def run_agent(user_message: str):

    server = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
    )

    # --------------------------------------------------------
    # MCP Connection
    # --------------------------------------------------------

    async with Client(server) as mcp:

        print("[MCP] Connected")

        # ----------------------------------------------------
        # اكتشاف الأدوات
        # ----------------------------------------------------

        tools_result = await mcp.list_tools()

        print(
            "[MCP] Tools:",
            [
                tool.name
                for tool in tools_result.tools
            ]
        )

        groq_tools = convert_mcp_tools_to_groq(
            tools_result.tools
        )

        # ----------------------------------------------------
        # System Prompt
        # ----------------------------------------------------

        messages = [

            {
                "role": "system",

                "content": f"""
أنت مساعد ذكي لمتجر إلكتروني اسمه Nour Ops Assistant.

لديك أدوات MCP للوصول إلى بيانات المتجر.

الأدوات المتاحة تشمل:

- get_order_status
- check_inventory
- execute_sql
- analyze_inventory

استخدم الأدوات عندما تحتاج إلى بيانات حقيقية.

لا تخترع أي بيانات.

قواعد SQL:

- استخدم SELECT فقط.
- ممنوع INSERT.
- ممنوع UPDATE.
- ممنوع DELETE.
- ممنوع DROP.
- ممنوع ALTER.
- ممنوع CREATE.

استخدم أسماء الجداول والأعمدة الموجودة في Schema.

عند طلب تحليل المخزون أو تقرير عنه:
استخدم analyze_inventory عندما يكون مناسبًا.

عند طلب بيانات محددة أو استعلام مخصص:
استخدم execute_sql.

عند السؤال عن منتج محدد:
يمكنك استخدام check_inventory.

عند السؤال عن طلب محدد:
استخدم get_order_status.

بعد الحصول على البيانات:
حللها بدقة ثم قدم إجابة واضحة ومختصرة.

لا تضف أرقامًا أو معلومات غير موجودة في النتائج.

Database Schema:

{get_database_schema()}

أجب باللغة العربية.
"""
            },

            {
                "role": "user",

                "content": user_message
            }

        ]

        # ====================================================
        # Agent Loop
        # ====================================================

        while True:

            response = client.chat.completions.create(

                model=MODEL,

                messages=messages,

                tools=groq_tools,

                tool_choice="auto",
            )

            message = response.choices[0].message

            # ------------------------------------------------
            # إضافة رد AI
            # ------------------------------------------------

            messages.append(message)

            # ------------------------------------------------
            # الإجابة النهائية
            # ------------------------------------------------

            if not message.tool_calls:

                return message.content

            # =================================================
            # تنفيذ الأدوات
            # =================================================

            for tool_call in message.tool_calls:

                tool_name = tool_call.function.name

                try:

                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                except Exception:

                    arguments = {}

                print(
                    f"\n[Agent] يستخدم MCP Tool: {tool_name}"
                )

                print(
                    f"[Agent] المعطيات: {arguments}"
                )

                # ------------------------------------------------
                # استدعاء MCP
                # ------------------------------------------------

                try:

                    result = await mcp.call_tool(
                        tool_name,
                        arguments,
                    )

                    # --------------------------------------------
                    # استخدام structured_content إن وجد
                    # --------------------------------------------

                    if result.structured_content:

                        result_text = json.dumps(
                            result.structured_content,
                            ensure_ascii=False
                        )

                    else:

                        result_text = "\n".join(

                            getattr(
                                item,
                                "text",
                                str(item)
                            )

                            for item in result.content
                        )

                except Exception as error:

                    result_text = json.dumps(
                        {
                            "error": str(error)
                        },
                        ensure_ascii=False
                    )

                print(
                    f"[Agent] نتيجة MCP Tool: {result_text}"
                )

                # ------------------------------------------------
                # إعادة النتيجة إلى AI
                # ------------------------------------------------

                messages.append(
                    {
                        "role": "tool",

                        "tool_call_id": tool_call.id,

                        "content": result_text,
                    }
                )


# ============================================================
# Wrapper
# ============================================================

def run_agent_loop(user_message: str):

    return asyncio.run(
        run_agent(user_message)
    )