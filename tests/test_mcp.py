import asyncio

from mcp.client.session import (
    ClientSession,
)
from mcp.client.stdio import (
    StdioServerParameters,
    stdio_client,
)

from config import MCP_SERVER_PATH


async def check_mcp():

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
        ) as client:

            await client.initialize()

            result = (
                await client.list_tools()
            )

            names = {
                tool.name
                for tool in result.tools
            }

            assert (
                "get_order_status"
                in names
            )

            assert (
                "check_inventory"
                in names
            )

            assert (
                "execute_sql"
                in names
            )

            assert (
                "analyze_inventory"
                in names
            )

            assert (
                "update_inventory"
                in names
            )

            assert (
                "update_order_status"
                in names
            )

            assert (
                "get_schema"
                in names
            )


def test_mcp_tools():

    asyncio.run(
        check_mcp()
    )