import os
import json
import asyncio

from dotenv import load_dotenv
from groq import Groq
from mcp import Client, StdioServerParameters


load_dotenv()


client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


MODEL = os.getenv(
    "MODEL",
    "openai/gpt-oss-20b"
)


SERVER_PARAMS = StdioServerParameters(
    command="python",
    args=["mcp_server.py"],
)


def convert_mcp_tools_to_groq(
    mcp_tools
):

    tools = []

    for tool in mcp_tools:

        schema = dict(
            tool.input_schema
        )

        # ----------------------------------------------------
        # لا نعرض role و user للنموذج
        # ----------------------------------------------------

        properties = schema.get(
            "properties",
            {}
        )

        properties.pop(
            "role",
            None
        )

        properties.pop(
            "user",
            None
        )

        required = schema.get(
            "required",
            []
        )

        required = [
            field
            for field in required
            if field not in {
                "role",
                "user",
            }
        ]

        schema["properties"] = properties
        schema["required"] = required

        tools.append(
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": (
                        tool.description or ""
                    ),
                    "parameters": schema,
                },
            }
        )

    return tools


def extract_mcp_result(
    result
):

    structured = getattr(
        result,
        "structured_content",
        None,
    )

    if structured:

        if (
            isinstance(
                structured,
                dict
            )
        ):

            if "result" in structured:

                return structured["result"]

            return structured

        return structured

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
            None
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


async def _execute_confirmed_action(
    action,
    arguments,
    role,
    user,
):

    async with Client(
        SERVER_PARAMS
    ) as mcp:

        tools_result = await mcp.list_tools()

        available_tools = {
            tool.name
            for tool in tools_result.tools
        }

        if action not in available_tools:

            return {
                "error":
                f"MCP Tool غير موجودة: {action}"
            }

        final_arguments = dict(
            arguments
        )

        # ----------------------------------------------------
        # الهوية والصلاحية تأتي من التطبيق
        # وليس من LLM
        # ----------------------------------------------------

        final_arguments[
            "confirmed"
        ] = True

        final_arguments[
            "role"
        ] = role

        final_arguments[
            "user"
        ] = user

        result = await mcp.call_tool(
            action,
            final_arguments,
        )

        return extract_mcp_result(
            result
        )


def execute_confirmed_action(
    action,
    arguments,
    role,
    user,
):

    return asyncio.run(
        _execute_confirmed_action(
            action,
            arguments,
            role,
            user,
        )
    )


async def _run_agent(
    user_message,
    role,
    user,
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

        groq_tools = (
            convert_mcp_tools_to_groq(
                tools_result.tools
            )
        )

        messages = [

            {
                "role": "system",
                "content": f"""
أنت مساعد عمليات ذكي لمتجر Nour Ops Assistant.

المستخدم الحالي:
{user}

الصلاحية:
{role}

استخدم MCP للوصول إلى البيانات الحقيقية.

قواعد صارمة:

- لا تخترع بيانات.
- لا تخبر المستخدم بمعلومات غير موجودة في نتائج الأدوات.
- استخدم get_order_status للطلبات.
- استخدم check_inventory للمنتجات.
- استخدم analyze_inventory للتقارير.
- استخدم execute_sql عند الحاجة إلى استعلامات مرنة.
- execute_sql للقراءة فقط.
- عمليات التعديل تحتاج إلى Confirmation.
- لا تعتبر العملية ناجحة إلا إذا returned updated=true.
- لا تطلب من المستخدم كتابة SQL بنفسه إذا كان بإمكانك توليده.
- استخدم Schema عند الحاجة إلى Text-to-SQL.
- كن مختصرًا وواضحًا.
""",
            },

            {
                "role": "user",
                "content": user_message,
            },

        ]

        while True:

            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                tools=groq_tools,
                tool_choice="auto",
            )

            message = (
                response.choices[0].message
            )

            assistant_message = {
                "role": "assistant"
            }

            if message.content:

                assistant_message[
                    "content"
                ] = message.content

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
                                "name":
                                call.function.name,
                                "arguments":
                                call.function.arguments,
                            },
                        }
                    )

            messages.append(
                assistant_message
            )

            if not message.tool_calls:

                return message.content

            for tool_call in (
                message.tool_calls
            ):

                tool_name = (
                    tool_call.function.name
                )

                try:

                    arguments = json.loads(
                        tool_call.function.arguments
                    )

                except Exception:

                    arguments = {}

                # ------------------------------------------------
                # الهوية لا تأتي من LLM
                # ------------------------------------------------

                arguments.pop(
                    "role",
                    None
                )

                arguments.pop(
                    "user",
                    None
                )

                arguments[
                    "role"
                ] = role

                arguments[
                    "user"
                ] = user

                print(
                    f"\n[Agent] يستخدم MCP Tool: "
                    f"{tool_name}"
                )

                print(
                    f"[Agent] المعطيات: "
                    f"{arguments}"
                )

                result = await mcp.call_tool(
                    tool_name,
                    arguments,
                )

                tool_result = (
                    extract_mcp_result(
                        result
                    )
                )

                print(
                    "[Agent] نتيجة MCP Tool:",
                    json.dumps(
                        tool_result,
                        ensure_ascii=False,
                    ),
                )

                # ------------------------------------------------
                # Confirmation
                # ------------------------------------------------

                if (
                    isinstance(
                        tool_result,
                        dict,
                    )
                    and tool_result.get(
                        "requires_confirmation"
                    )
                ):

                    clean_arguments = dict(
                        arguments
                    )

                    clean_arguments.pop(
                        "role",
                        None
                    )

                    clean_arguments.pop(
                        "user",
                        None
                    )

                    return {
                        "requires_confirmation": True,
                        "action":
                            tool_result.get(
                                "action",
                                tool_name,
                            ),
                        "arguments":
                            clean_arguments,
                        "message":
                            tool_result.get(
                                "message",
                                "هل تريد تنفيذ العملية؟",
                            ),
                    }

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id":
                            tool_call.id,
                        "content":
                            json.dumps(
                                tool_result,
                                ensure_ascii=False,
                            ),
                    }
                )


def run_agent_loop(
    user_message,
    role="readonly",
    user="console_user",
):

    return asyncio.run(
        _run_agent(
            user_message,
            role,
            user,
        )
    )