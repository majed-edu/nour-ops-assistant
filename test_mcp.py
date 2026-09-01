import asyncio

from mcp import Client, StdioServerParameters


async def main():

    server = StdioServerParameters(
        command="python",
        args=["mcp_server.py"],
    )

    async with Client(server) as client:

        print("MCP connected successfully!")

        result = await client.list_tools()

        print("\nTools:")

        for tool in result.tools:
            print("-", tool.name)

        print("\nTesting get_order_status...")

        result = await client.call_tool(
            "get_order_status",
            {
                "order_id": "4521"
            },
        )

        print(result)


asyncio.run(main())