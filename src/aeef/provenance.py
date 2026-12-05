"""Non-secret provenance for repeatable CLI evaluation records."""

import hashlib
import os
from importlib.metadata import version
from pathlib import Path
from typing import Any

from aeef.providers import SYSTEM


def configuration(
    live: bool, input_rate: float | None, output_rate: float | None
) -> dict[str, Any]:
    package = Path(__file__).parent
    sources = b"".join(
        p.name.encode() + b"\0" + p.read_bytes() for p in sorted(package.glob("*.py"))
    )
    lock = Path("requirements.lock")
    return {
        "live": live,
        "model": os.environ.get("AEEF_MODEL") if live else None,
        "provider": "openai" if live else None,
        "prompt_sha256": hashlib.sha256(SYSTEM.encode()).hexdigest() if live else None,
        "source_sha256": hashlib.sha256(sources).hexdigest(),
        "dependency_lock_sha256": hashlib.sha256(lock.read_bytes()).hexdigest()
        if lock.exists()
        else None,
        "dependency_versions": {name: version(name) for name in ("openai", "mcp", "pydantic")},
        "ci_revision": os.environ.get("GITHUB_SHA"),
        "input_usd_per_million": input_rate,
        "output_usd_per_million": output_rate,
        "max_output_tokens": 2400 if live else None,
        "request_timeout_seconds": 45 if live else None,
        "max_retries": 1 if live else None,
    }
