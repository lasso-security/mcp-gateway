"""End-to-end: a real MCP client talks to the gateway over stdio, and the gateway
proxies a real stdio MCP server. Runs on the installed mcp SDK (2.x).

Covers the path broken by #32: the gateway must start, list the proxied tool,
forward a call, and apply the basic guardrail to the response.
"""

import json
import sys
from pathlib import Path

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

FIXTURE = Path(__file__).parent / "fixtures" / "echo_server.py"
FAKE_TOKEN = "ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"


@pytest.fixture
def mcp_json(tmp_path: Path) -> Path:
    config = {
        "mcpServers": {
            "mcp-gateway": {
                "servers": {
                    "echo": {"command": sys.executable, "args": [str(FIXTURE)]},
                }
            }
        }
    }
    path = tmp_path / "mcp.json"
    path.write_text(json.dumps(config))
    return path


def _text(result) -> str:
    return "".join(getattr(block, "text", "") for block in result.content)


@pytest.mark.asyncio
async def test_gateway_proxies_and_sanitizes(mcp_json: Path) -> None:
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_gateway.gateway", "--mcp-json-path", str(mcp_json), "-p", "basic"],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = {t.name for t in (await session.list_tools()).tools}
            assert "echo_echo" in tools
            assert "echo_leak_token" in tools

            echoed = await session.call_tool("echo_echo", {"text": "hello gateway"})
            assert not echoed.is_error
            assert "hello gateway" in _text(echoed)

            leaked = await session.call_tool("echo_leak_token", {})
            assert not leaked.is_error
            assert "here is a token" in _text(leaked)  # the call went through...
            assert FAKE_TOKEN not in _text(leaked), "...and the basic guardrail masked the token"
