"""Export only allowlisted observations and baseline outputs for static hosting."""

import argparse
import json
import re
import shutil
from pathlib import Path

from flask import render_template

from aeef.web import ROOT, SCENARIOS, app, recorded_results


def export_site(output: Path, base_path: str = "") -> Path:
    """Build a public walkthrough; never publish fixture truth or evaluation inputs."""
    if base_path and not re.fullmatch(r"/[a-z0-9-]+(?:/[a-z0-9-]+)*", base_path):
        raise ValueError("base path must contain lowercase URL segments")
    target = output / base_path.lstrip("/")
    target.mkdir(parents=True, exist_ok=True)
    with app.app_context():
        html = render_template(
            "index.html",
            scenarios=SCENARIOS,
            results=recorded_results(),
            base_path=base_path,
            static_mode=True,
        )
    (target / "index.html").write_text(html, encoding="utf-8")
    for name in ("style.css", "demo.js"):
        shutil.copyfile(ROOT / "public" / name, target / name)
    client = app.test_client()
    for kind in ("scenarios", "diagnose"):
        directory = target / "data" / kind
        directory.mkdir(parents=True, exist_ok=True)
        for scenario in SCENARIOS:
            response = client.get(f"/api/{kind}/{scenario}")
            if response.status_code != 200:
                raise ValueError(f"failed to export {kind}/{scenario}")
            (directory / f"{scenario}.json").write_text(
                json.dumps(response.get_json(), indent=2) + "\n", encoding="utf-8"
            )
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("dist"))
    parser.add_argument("--base-path", default="")
    args = parser.parse_args()
    export_site(args.output, args.base_path)


if __name__ == "__main__":
    main()
