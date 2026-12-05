from aeef.provenance import configuration


def test_run_provenance_is_specific_and_secret_free(monkeypatch):
    monkeypatch.setenv("AEEF_MODEL", "example-model")
    monkeypatch.setenv("OPENAI_API_KEY", "sensitive-do-not-record")
    settings = configuration(True, 1, 2)
    assert settings["model"] == "example-model"
    assert len(settings["prompt_sha256"]) == 64
    assert len(settings["source_sha256"]) == 64
    assert len(settings["dependency_lock_sha256"]) == 64
    assert settings["input_usd_per_million"] == 1
    assert "sensitive-do-not-record" not in str(settings)
    assert configuration(False, None, None)["model"] is None
