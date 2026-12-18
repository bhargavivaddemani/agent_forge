"""Calls the leave records MCP server and returns its answer.

Any failure is reported as ConnectionError so the generated agent's retry applies.
"""
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


async def _call(student_id: str) -> dict:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    params = StdioServerParameters(
        command=sys.executable, args=["-m", "forge.tools.leave_records_mcp"], cwd=str(ROOT)
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            reply = await session.call_tool("leave_days", {"student_id": student_id})
            return json.loads(reply.content[0].text)


def mcp_leave_records(state: dict) -> dict:
    try:
        import mcp  # noqa: F401
    except ImportError as error:  # a setup problem, not an outage: do not retry or hide it
        raise RuntimeError("the mcp package is missing: run pip install -r requirements.txt") from error
    try:
        return asyncio.run(_call(state["request"]["student_id"]))
    except Exception as error:
        raise ConnectionError(f"MCP leave records call failed: {error}") from error
