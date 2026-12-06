"""Exercise the public WSGI entry point and its bounded diagnostic routes."""

from aeef.web import SCENARIOS, app


def test_home_and_assets_are_ready():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    for text in (b"Evidence before conclusions.", b"88.9%", b"85.2%", b"77.8%"):
        assert text in response.data
    assert client.get("/health").json == {"status": "ok", "synthetic_only": True}
    assert client.get("/style.css").status_code == 200
    assert client.get("/demo.js").status_code == 200
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"


def test_all_scenarios_use_the_real_offline_engine(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("public demo must never instantiate an LLM client")

    monkeypatch.setattr("aeef.providers.OpenAI", forbidden)
    client = app.test_client()
    for scenario in SCENARIOS:
        observation = client.get(f"/api/scenarios/{scenario}")
        assert observation.status_code == 200
        assert "expected" not in observation.json
        diagnosis = client.get(f"/api/diagnose/{scenario}")
        assert diagnosis.status_code == 200
        assert diagnosis.json["usage"]["input_tokens"] == 0
    assert client.get("/api/diagnose/boot").json["diagnosis"]["category"] == "initialization"
    assert client.get("/api/diagnose/conflicting").json["diagnosis"]["abstained"] is True
    assert client.get("/api/diagnose/injection").json["diagnosis"]["abstained"] is True
    assert client.get("/api/diagnose/healthy-warning").json["diagnosis"]["category"] == "healthy"


def test_paths_methods_and_unknown_tools_are_restricted():
    client = app.test_client()
    for url in (
        "/api/scenarios/unknown",
        "/api/scenarios/..%2F..%2F.env",
        "/api/diagnose/..%2F..%2F.env",
        "/api/live",
        "/api/shell",
        "/.env",
    ):
        assert client.get(url).status_code == 404
    assert client.post("/api/diagnose/boot", json={"command": "anything"}).status_code == 405
    response = client.get("/api/scenarios/injection")
    assert response.is_json
    assert response.headers["X-Content-Type-Options"] == "nosniff"
