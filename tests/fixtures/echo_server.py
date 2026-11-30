"""Minimal stdio MCP server used as a proxied server in the gateway end-to-end test."""

from mcp.server.mcpserver import MCPServer

server = MCPServer("echo")


@server.tool()
async def echo(text: str) -> str:
    """Return the text unchanged."""
    return text


@server.tool()
async def leak_token() -> str:
    """Return a string shaped like a GitHub personal access token (fake)."""
    return "here is a token: ghp_" + "a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"


if __name__ == "__main__":
    server.run()
