"""Official MCP SDK stdio server. Fixed fixture root, no shell or model calls."""

from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from aeef.dataset import read_fixture
from aeef.diagnostics import SIGNATURES, baseline
from aeef.models import Diagnosis
from aeef.validation import gate

ROOT = Path.cwd() / "fixtures" / "development"
server = FastMCP("Synthetic device diagnostics")


@server.tool()
def read_device_logs(fixture_name: str) -> dict[str, Any]:
    """Read observations only from a bounded development fixture filename."""
    return read_fixture(ROOT, fixture_name).observation.model_dump(mode="json")


@server.tool()
def parse_runtime_trace(fixture_name: str) -> dict[str, Any]:
    """Summarize synthetic trace durations without running a workload."""
    trace = read_fixture(ROOT, fixture_name).observation.trace_ms
    return {"samples": len(trace), "max_ms": max(trace) if trace else None}


@server.tool()
def inspect_device_configuration(fixture_name: str) -> dict[str, str]:
    """Read simulator configuration, with no environment access."""
    return read_fixture(ROOT, fixture_name).observation.configuration


@server.tool()
def lookup_error_signature(code: str) -> str:
    """Return an allowlisted synthetic signature interpretation."""
    if len(code) > 64:
        raise ValueError("code too long")
    return SIGNATURES[code].value if code in SIGNATURES else "unknown"


@server.tool()
def validate_diagnostic_evidence(fixture_name: str, diagnosis_json: str) -> dict[str, Any]:
    """Apply deterministic support policy; never establish physical root cause."""
    if len(diagnosis_json) > 32000:
        raise ValueError("proposal too large")
    observation = read_fixture(ROOT, fixture_name).observation
    return gate(observation, Diagnosis.model_validate_json(diagnosis_json)).model_dump(mode="json")


@server.tool()
def diagnose_fixture(fixture_name: str) -> dict[str, Any]:
    """Run the read-only baseline on a development observation."""
    return baseline(read_fixture(ROOT, fixture_name).observation).model_dump(mode="json")


if __name__ == "__main__":
    server.run(transport="stdio")
