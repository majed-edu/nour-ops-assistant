import asyncio
import json
from typing import Any

from groq import Groq
from mcp.client.stdio import (
    StdioServerParameters,
    stdio_client,
)
from mcp.client.session import ClientSession

from audit import audit
from config import (
    GROQ_API_KEY,
    GROQ_MODEL,
    MCP_SERVER_PATH,
)
from permissions import (
    require_read,
    require_write,
)


client = Groq(
    api_key=GROQ_API_KEY
)


SYSTEM_PROMPT = """
أنت Nour Ops Assistant، مساعد عمليات للشركة.

لديك إمكانية الوصول إلى أدوات MCP الخاصة بالطلبات والمخزون.

القواعد:

1. استخدم الأدوات عندما تحتاج بيانات حقيقية من قاعدة البيانات.
2. لا تخمن معلومات الطلبات أو المنتجات.
3. استخدم get_order_status للاستعلام عن الطلب.
4. استخدم check_inventory للاستعلام عن منتج محدد.
5. استخدم analyze_inventory لتحليل المخزون.
6. استخدم execute_sql فقط للاستعلامات SELECT.
7. استخدم get_schema إذا احتجت معرفة بنية قاعدة البيانات.
8. عمليات التعديل تحتاج confirmation.
9. لا تعتبر عملية التعديل ناجحة إلا إذا أعادت الأداة updated=true.
10. أجب بالعربية بشكل واضح ومختصر.
11. إذا كانت النتيجة تحتوي عدة منتجات، استخدم جدول Markdown مناسب.
12. لا تنفذ SQL خطيرًا أو غير متعلق ببيانات الشركة.
"""


pending_confirmations: dict[str, dict] = {}


def convert_mcp_tools_to_groq(
    tools,
) -> list[dict]:

    result = []

    for tool in tools:

        schema = getattr(
            tool,
            "input_schema",
            None,
        )

        if schema is None:
            schema = {
                "type": "object",
                "properties": {},
            }

        result.append(
            {
                "type": "function",

                "function": {
                    "name":
                        tool.name,

                    "description":
                        tool.description
                        or "",

                    "parameters":
                        schema,
                },
            }
        )

    return result


def extract_tool_result(result) -> Any:

    structured = getattr(
        result,
        "structured_content",
        None,
    )

    if structured:
        if isinstance(
            structured,
            dict,
        ):
            return structured.get(
                "result",
                structured,
            )

        return structured

    content = getattr(
        result,
        "content",
        [],
    )

    texts = []

    for item in content:

        text = getattr(
            item,
            "text",
            None,
        )

        if text:
            texts.append(text)

    if not texts:
        return {}

    combined = "\n".join(texts)

    try:
        parsed = [
            json.loads(text)
            for text in texts
        ]

        if len(parsed) == 1:
            return parsed[0]

        return parsed

    except json.JSONDecodeError:

        return combined


def is_write_tool(
    tool_name: str,
) -> bool:

    return tool_name in {
        "update_inventory",
        "update_order_status",
    }


def confirmation_key(
    user: str,
) -> str:

    return user


async def execute_confirmed_action(
    action: str,
    arguments: dict,
    role: str,
    user: str,
):

    require_write(role)

    if action not in {
        "update_inventory",
        "update_order_status",
    }:
        raise ValueError(
            "عملية التعديل غير مسموحة."
        )

    key = confirmation_key(user)

    pending = pending_confirmations.get(
        key
    )

    if not pending:
        raise ValueError(
            "لا توجد عملية معلقة تحتاج إلى تأكيد."
        )

    if pending["action"] != action:
        raise ValueError(
            "عملية التأكيد لا تطابق العملية المعلقة."
        )

    expected_arguments = pending[
        "arguments"
    ]

    for name, value in expected_arguments.items():

        if arguments.get(name) != value:
            raise ValueError(
                "بيانات التأكيد لا تطابق العملية الأصلية."
            )

    server = StdioServerParameters(
        command="python",
        args=[
            MCP_SERVER_PATH,
        ],
    )

    async with stdio_client(server) as (
        read_stream,
        write_stream,
    ):

        async with ClientSession(
            read_stream,
            write_stream,
        ) as session:

            await session.initialize()

            result = await session.call_tool(
                action,
                arguments={
                    **expected_arguments,
                    "confirmed": True,
                },
            )

            data = extract_tool_result(
                result
            )

            pending_confirmations.pop(
                key,
                None,
            )

            audit(
                "CONFIRMED_WRITE",
                user=user,
                role=role,
                details={
                    "action":
                        action,
                    "arguments":
                        expected_arguments,
                    "result":
                        data,
                },
                success=True,
            )

            return data


async def run_agent(
    user_message: str,
    role: str = "readonly",
    user: str = "api_user",
):

    require_read(role)

    server = StdioServerParameters(
        command="python",
        args=[
            MCP_SERVER_PATH,
        ],
    )

    async with stdio_client(server) as (
        read_stream,
        write_stream,
    ):

        async with ClientSession(
            read_stream,
            write_stream,
        ) as session:

            await session.initialize()

            tools_result = (
                await session.list_tools()
            )

            tools = tools_result.tools

            print(
                "[MCP] Connected"
            )

            print(
                "[MCP] Tools:",
                [
                    tool.name
                    for tool in tools
                ],
            )

            groq_tools = (
                convert_mcp_tools_to_groq(
                    tools
                )
            )

            messages = [
                {
                    "role":
                        "system",

                    "content":
                        SYSTEM_PROMPT,
                },

                {
                    "role":
                        "user",

                    "content":
                        user_message,
                },
            ]

            for _ in range(5):

                response = client.chat.completions.create(
                    model=GROQ_MODEL,
                    messages=messages,
                    tools=groq_tools,
                    tool_choice="auto",
                    temperature=0,
                )

                message = response.choices[
                    0
                ].message

                tool_calls = (
                    message.tool_calls
                    or []
                )

                if not tool_calls:

                    answer = (
                        message.content
                        or "لم أتمكن من الحصول على إجابة."
                    )

                    return answer

                messages.append(
                    {
                        "role":
                            "assistant",

                        "content":
                            message.content
                            or "",

                        "tool_calls": [
                            {
                                "id":
                                    call.id,

                                "type":
                                    "function",

                                "function": {
                                    "name":
                                        call.function.name,

                                    "arguments":
                                        call.function.arguments,
                                },
                            }

                            for call in tool_calls
                        ],
                    }
                )

                for call in tool_calls:

                    tool_name = (
                        call.function.name
                    )

                    try:
                        arguments = json.loads(
                            call.function.arguments
                        )

                    except json.JSONDecodeError:
                        arguments = {}

                    print(
                        f"\n[Agent] يستخدم MCP Tool: "
                        f"{tool_name}"
                    )

                    print(
                        "[Agent] المعطيات:",
                        arguments,
                    )

                    if is_write_tool(
                        tool_name
                    ):

                        if not is_admin(
                            role
                        ):
                            tool_result = {
                                "error":
                                    "لا توجد صلاحية للتعديل."
                            }

                        else:

                            key = confirmation_key(
                                user
                            )

                            pending_confirmations[
                                key
                            ] = {
                                "action":
                                    tool_name,

                                "arguments":
                                    arguments,
                            }

                            tool_result = {
                                "requires_confirmation":
                                    True,

                                "action":
                                    tool_name,

                                "arguments":
                                    arguments,

                                "message":
                                    "هذه العملية تحتاج إلى تأكيد."
                            }

                    else:

                        result = (
                            await session.call_tool(
                                tool_name,
                                arguments,
                            )
                        )

                        tool_result = (
                            extract_tool_result(
                                result
                            )
                        )

                        print(
                            "[Agent] نتيجة MCP Tool:",
                            tool_result,
                        )

                    messages.append(
                        {
                            "role":
                                "tool",

                            "tool_call_id":
                                call.id,

                            "content":
                                json.dumps(
                                    tool_result,
                                    ensure_ascii=False,
                                ),
                        }
                    )

            return (
                "تعذر إكمال العملية بعد عدة محاولات."
            )


def is_admin(role: str) -> bool:
    return role == "admin"


def run_agent_loop(
    user_message: str,
    role: str = "readonly",
    user: str = "console_user",
):

    return asyncio.run(
        run_agent(
            user_message,
            role=role,
            user=user,
        )
    )