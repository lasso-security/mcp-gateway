from unittest.mock import Mock

import pytest
from mcp.types import CallToolResult, TextContent

from mcp_gateway.plugins.base import PluginContext
from mcp_gateway.plugins.tracing.xetrack import XetrackParams, XetrackTracingPlugin


@pytest.fixture
def tracing_plugin(monkeypatch):
    monkeypatch.setattr(XetrackParams, "FLATTEN_RESPONSE", True)
    plugin = XetrackTracingPlugin()
    plugin.tracker = Mock()
    return plugin


def test_records_tool_result_with_no_content(tracing_plugin):
    result = CallToolResult(content=[], structuredContent={"count": 0})
    context = PluginContext("example", "tool", "count_items", response=result)

    assert tracing_plugin.process_response(context) is result

    tracing_plugin.tracker.log.assert_called_once()
    event = tracing_plugin.tracker.log.call_args.args[0]
    assert event["capability_name"] == "count_items"
    assert event["content"] == []


def test_records_text_resource_as_one_event(tracing_plugin):
    result = (b"example", "text/plain")
    context = PluginContext("example", "resource", "readme", response=result)

    assert tracing_plugin.process_response(context) is result

    tracing_plugin.tracker.log.assert_called_once()
    event = tracing_plugin.tracker.log.call_args.args[0]
    assert event["content"] == "example"
    assert event["mime_type"] == "text/plain"


def test_keeps_one_event_per_tool_content_item(tracing_plugin):
    result = CallToolResult(
        content=[
            TextContent(type="text", text="first"),
            TextContent(type="text", text="second"),
        ]
    )
    context = PluginContext("example", "tool", "list_items", response=result)

    tracing_plugin.process_response(context)

    events = [call.args[0] for call in tracing_plugin.tracker.log.call_args_list]
    assert [event["content_text"] for event in events] == ["first", "second"]
    assert events[0]["call_id"] == events[1]["call_id"]
