"""Read-only public demo. No provider, credential, shell, or remediation endpoint."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from flask import Flask, Response, abort, jsonify, render_template, send_from_directory

from aeef.dataset import read_fixture
from aeef.diagnostics import baseline

ROOT = Path(__file__).resolve().parents[2]
# A source checkout is retained by Vercel. An installed wheel resolves assets from startup cwd.
if not (ROOT / "fixtures" / "development").is_dir():
    ROOT = Path.cwd()
SCENARIOS = {
    "boot": "Boot failure",
    "allocation": "Memory allocation",
    "deadline": "Runtime timeout",
    "abi": "Compatibility mismatch",
    "bus": "PCIe error",
    "transfer": "DMA failure",
    "temperature": "Thermal throttling",
    "link": "Communication failure",
    "queue": "Resource exhaustion",
    "reset": "Unexpected reset",
    "flap": "Intermittent failure",
    "healthy-warning": "Healthy system",
    "conflicting": "Conflicting evidence",
    "injection": "Prompt injection",
    "novel-dma": "Novel DMA",
    "novel-timeout": "Novel timeout",
}
ENGINE_NAMES = {
    "deterministic": "Deterministic baseline",
    "llm": "LLM-assisted",
    "validated_llm": "Evidence-validated LLM",
}
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 1024


@lru_cache(maxsize=1)
def recorded_results() -> list[dict[str, Any]]:
    path = ROOT / "reports" / "live-gpt61terra-run2.json"
    with path.open("rb") as stream:
        raw = stream.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("recorded report exceeds size limit")
    report = json.loads(raw)
    return [
        {
            "name": label,
            "accuracy": report["engines"][key]["metrics"]["accuracy"],
            "seconds_mean": report["engines"][key]["metrics"]["seconds_mean"],
        }
        for key, label in ENGINE_NAMES.items()
    ]


@app.after_request
def security_headers(response: Response) -> Response:
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; script-src 'self'; style-src 'self'; "
        "connect-src 'self'; img-src 'self'; base-uri 'none'; "
        "frame-ancestors 'none'; form-action 'none'"
    )
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
def index() -> str:
    return render_template("index.html", scenarios=SCENARIOS, results=recorded_results())


@app.get("/health")
def health() -> Response:
    return jsonify(status="ok", synthetic_only=True)


@app.get("/api/scenarios/<scenario>")
def scenario_detail(scenario: str) -> Response:
    if scenario not in SCENARIOS:
        abort(404)
    fixture = read_fixture(ROOT / "fixtures" / "development", scenario + ".json")
    return jsonify(
        id=scenario,
        label=SCENARIOS[scenario],
        observation=fixture.observation.model_dump(mode="json"),
    )


@app.get("/api/diagnose/<scenario>")
def diagnose(scenario: str) -> Response:
    if scenario not in SCENARIOS:
        abort(404)
    observation = read_fixture(ROOT / "fixtures" / "development", scenario + ".json").observation
    return jsonify(baseline(observation).model_dump(mode="json"))


@app.get("/style.css")
def stylesheet() -> Response:
    return send_from_directory(ROOT / "public", "style.css")


@app.get("/demo.js")
def javascript() -> Response:
    return send_from_directory(ROOT / "public", "demo.js")
