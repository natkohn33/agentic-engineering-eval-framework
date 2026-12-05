"""Real subprocess JSON-RPC round-trip through the official MCP client."""

import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.asyncio
async def test_stdio_tools():
    async with (
        stdio_client(
            StdioServerParameters(command=sys.executable, args=["-m", "aeef.mcp_server"])
        ) as streams,
        ClientSession(*streams) as session,
    ):
        await session.initialize()
        tools = await session.list_tools()
        assert {t.name for t in tools.tools} == {
            "read_device_logs",
            "parse_runtime_trace",
            "inspect_device_configuration",
            "lookup_error_signature",
            "validate_diagnostic_evidence",
            "diagnose_fixture",
        }
        result = await session.call_tool("read_device_logs", {"fixture_name": "boot.json"})
        assert not result.isError
        assert "expected" not in str(result.content)
        result = await session.call_tool("read_device_logs", {"fixture_name": "../../LICENSE"})
        assert result.isError
        result = await session.call_tool("lookup_error_signature", {"code": "DMA_FAULT"})
        assert not result.isError and "dma_failure" in str(result.content)
        result = await session.call_tool("parse_runtime_trace", {"fixture_name": "boot.json"})
        assert not result.isError
