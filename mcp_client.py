"""
mcp_client.py

MCP Client الخاص بالمشروع.

المسار:

AI Agent
    ↓
MCP Client
    ↓
MCP Server
    ↓
Tools
    ↓
Database
"""

"""
mcp_client.py

إنشاء MCP Client للاتصال بـ MCP Server.
"""

import sys

from mcp import Client, StdioServerParameters


def create_mcp_client():

    server = StdioServerParameters(
        command=sys.executable,
        args=["mcp_server.py"],
    )

    return Client(server)