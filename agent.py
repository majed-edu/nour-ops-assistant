import os
import json
import asyncio

from dotenv import load_dotenv
from groq import Groq
from mcp import Client, StdioServerParameters


load_dotenv()


# ============================================================
# Groq
# ============================================================

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = "openai/gpt-oss-20b"


# ============================================================
# MCP Server
# ============================================================

SERVER_PARAMS = StdioServerParameters(
    command="python",
    args=["mcp_server.py"],
)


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
# استخراج نتيجة MCP
# ============================================================

def extract_mcp_result(result):

    # MCP 2.x
    structured = getattr(
        result,
        "structured_content",
        None,
    )

    if structured:

        if isinstance(structured, dict):

            if "result" in structured:
                return structured["result"]

            return structured

        return structured

    # fallback
    content = getattr(
        result,
        "content",
        [],
    )

    values = []

    for item in content:

        text = getattr(
            item,
            "text",
            None,
        )

        if text is None:
            continue

        try:
            values.append(
                json.loads(text)
            )
        except Exception:
            values.append(text)

    if len(values) == 1:
        return values[0]

    return values


# ============================================================
# تنفيذ عملية مؤكدة
# ============================================================

async def _execute_confirmed_action(
    action,
    arguments,
):

    async with Client(
        SERVER_PARAMS
    ) as mcp:

        tools_result = await mcp.list_tools()

        print("[MCP] Connected")

        print(
            "[MCP] Tools:",
            [
                tool.name
                for tool in tools_result.tools
            ],
        )

        # --------------------------------------------------------
        # التحقق من وجود الأداة
        # --------------------------------------------------------

        available_tools = {
            tool.name
            for tool in tools_result.tools
        }

        if action not in available_tools:

            return {
                "error": (
                    f"MCP Tool غير موجودة: {action}"
                )
            }

        # --------------------------------------------------------
        # إضافة التأكيد
        # --------------------------------------------------------

        final_arguments = dict(
            arguments
        )

        final_arguments["confirmed"] = True

        # --------------------------------------------------------
        # تنفيذ MCP Tool
        # --------------------------------------------------------

        result = await mcp.call_tool(
            action,
            final_arguments,
        )

        return extract_mcp_result(
            result
        )


# ============================================================
# دالة عامة يستخدمها main.py
# ============================================================

def execute_confirmed_action(
    action,
    arguments,
):

    return asyncio.run(
        _execute_confirmed_action(
            action,
            arguments,
        )
    )


# ============================================================
# Agent
# ============================================================

async def run_agent(
    user_message: str,
):

    async with Client(
        SERVER_PARAMS
    ) as mcp:

        # --------------------------------------------------------
        # الحصول على أدوات MCP
        # --------------------------------------------------------

        tools_result = await mcp.list_tools()

        print("[MCP] Connected")

        print(
            "[MCP] Tools:",
            [
                tool.name
                for tool in tools_result.tools
            ],
        )

        groq_tools = convert_mcp_tools_to_groq(
            tools_result.tools
        )

        # ========================================================
        # System Prompt
        # ========================================================

        messages = [

            {
                "role": "system",
                "content": """
أنت مساعد ذكي لمتجر إلكتروني اسمه Nour Ops Assistant.

لديك أدوات MCP للوصول إلى قاعدة بيانات المتجر.

الأدوات المتاحة:

- get_order_status
- check_inventory
- execute_sql
- analyze_inventory
- update_inventory
- update_order_status

استخدم الأدوات عندما تحتاج إلى بيانات حقيقية.

القواعد:

1. لا تخترع بيانات.
2. اعتمد على نتائج الأدوات.
3. execute_sql يسمح بـ SELECT فقط.
4. لا تستخدم INSERT أو UPDATE أو DELETE أو DROP أو ALTER أو CREATE.
5. عمليات تعديل البيانات تحتاج إلى تأكيد المستخدم.
6. عند طلب تعديل المخزون أو حالة الطلب، استدعِ أداة التعديل بدون confirmed.
7. إذا أعادت الأداة requires_confirmation=true، لا تنفذ العملية.
8. أعد طلب التأكيد إلى البرنامج.
9. لا تتعامل مع كلمة "نعم" كطلب جديد.
10. لا تقل إن العملية تمت إلا إذا أعادت الأداة updated=true.
11. عند الإجابة عن معلومات المتجر، استخدم البيانات الفعلية من الأدوات فقط.
""",
            },

            {
                "role": "user",
                "content": user_message,
            },

        ]

        # ========================================================
        # Agent Loop
        # ========================================================

        while True:

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=groq_tools,
                tool_choice="auto",
            )

            message = response.choices[0].message

            # ----------------------------------------------------
            # إضافة رد المساعد إلى المحادثة
            # ----------------------------------------------------

            assistant_message = {
                "role": "assistant",
            }

            if message.content:
                assistant_message["content"] = (
                    message.content
                )

            if message.tool_calls:

                assistant_message[
                    "tool_calls"
                ] = []

                for call in message.tool_calls:

                    assistant_message[
                        "tool_calls"
                    ].append(
                        {
                            "id": call.id,
                            "type": "function",
                            "function": {
                                "name": (
                                    call.function.name
                                ),
                                "arguments": (
                                    call.function.arguments
                                ),
                            },
                        }
                    )

            messages.append(
                assistant_message
            )

            # ----------------------------------------------------
            # إجابة نهائية
            # ----------------------------------------------------

            if not message.tool_calls:

                return message.content

            # ====================================================
            # تنفيذ الأدوات
            # ====================================================

            for tool_call in message.tool_calls:

                tool_name = (
                    tool_call.function.name
                )

                try:

                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                except Exception:

                    arguments = {}

                print(
                    f"\n[Agent] يستخدم MCP Tool: "
                    f"{tool_name}"
                )

                print(
                    f"[Agent] المعطيات: "
                    f"{arguments}"
                )

                # ------------------------------------------------
                # لا نسمح للـ AI بإرسال confirmed=True
                # ------------------------------------------------

                arguments.pop(
                    "confirmed",
                    None,
                )

                # ------------------------------------------------
                # استدعاء MCP
                # ------------------------------------------------

                result = await mcp.call_tool(
                    tool_name,
                    arguments,
                )

                tool_result = extract_mcp_result(
                    result
                )

                print(
                    "[Agent] نتيجة MCP Tool:",
                    json.dumps(
                        tool_result,
                        ensure_ascii=False,
                    ),
                )

                # =================================================
                # عملية تحتاج تأكيد
                # =================================================

                if (
                    isinstance(
                        tool_result,
                        dict,
                    )
                    and tool_result.get(
                        "requires_confirmation"
                    )
                ):

                    return {
                        "requires_confirmation": True,

                        "action": tool_result.get(
                            "action",
                            tool_name,
                        ),

                        "arguments": arguments,

                        "message": tool_result.get(
                            "message",
                            "هل تريد تنفيذ العملية؟",
                        ),
                    }

                # =================================================
                # إعادة نتيجة الأداة إلى النموذج
                # =================================================

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": (
                            tool_call.id
                        ),
                        "content": json.dumps(
                            tool_result,
                            ensure_ascii=False,
                        ),
                    }
                )


# ============================================================
# الدالة المستخدمة من main.py
# ============================================================

def run_agent_loop(
    user_message: str,
):

    return asyncio.run(
        run_agent(
            user_message
        )
    )