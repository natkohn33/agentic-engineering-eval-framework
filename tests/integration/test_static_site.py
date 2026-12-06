import json
from pathlib import Path

import pytest

from aeef.static_site import export_site
from aeef.web import SCENARIOS, app


@pytest.mark.parametrize("prefix", ["", "/agentic-engineering-demo"])
def test_static_export_matches_engine_without_truth(tmp_path: Path, prefix: str) -> None:
    target = export_site(tmp_path, prefix)
    html = (target / "index.html").read_text()
    assert f'href="{prefix}/style.css"' in html
    assert f'src="{prefix}/demo.js"' in html
    assert 'data-static="true"' in html
    assert "at build time" in html
    assert "View diagnosis" in html
    assert len(list(target.rglob("*.json"))) == 32
    client = app.test_client()
    for scenario in SCENARIOS:
        observation = json.loads((target / "data/scenarios" / f"{scenario}.json").read_text())
        assert set(observation) == {"id", "label", "observation"}
        output = json.loads((target / "data/diagnose" / f"{scenario}.json").read_text())
        assert output == client.get(f"/api/diagnose/{scenario}").get_json()
    assert not (target / "fixtures").exists()


def test_static_export_rejects_escaping_prefix(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        export_site(tmp_path, "/../outside")
