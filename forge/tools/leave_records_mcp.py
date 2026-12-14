"""The leave records tool as an MCP server.

Run it with:  python -m forge.tools.leave_records_mcp
(an MCP client starts it itself, see mcp_client.py)
"""
from mcp.server.mcpserver import MCPServer

from .leave_records import get_leave_days

server = MCPServer("leave-records")


@server.tool()
def leave_days(student_id: str) -> dict:
    """Remaining leave days for a student."""
    return get_leave_days(student_id)


if __name__ == "__main__":
    server.run()
