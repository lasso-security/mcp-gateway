import json

import pytest

from mcp_gateway.config import load_config


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_load_config_reads_utf8_with_or_without_bom(tmp_path, encoding):
    servers = {"café": {"command": "echo", "args": ["こんにちは"]}}
    config_path = tmp_path / "mcp.json"
    config_path.write_text(
        json.dumps({"mcpServers": {"gateway": {"servers": servers}}}, ensure_ascii=False),
        encoding=encoding,
    )

    assert load_config(str(config_path)) == servers
