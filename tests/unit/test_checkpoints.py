import json
from pathlib import Path

import pytest

from aeef.cli import main, write_checkpoint
from aeef.diagnostics import baseline
from aeef.evaluation import evaluate
from aeef.reporting import regression


def test_interruption_preserves_explicitly_incomplete_evidence(tmp_path):
    path = tmp_path / "partial.json"

    def interrupt(report):
        write_checkpoint(path, report)
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        evaluate(Path("fixtures"), "evaluation", {"baseline": baseline}, 1, interrupt)
    saved = json.loads(path.read_text())
    assert saved["completed"] is False
    assert saved["planned_attempts_per_engine"] == 18
    assert len(saved["engines"]["baseline"]["cases"]) == 1
    assert not path.with_suffix(".json.tmp").exists()


def test_cli_progress_and_complete_report(tmp_path, monkeypatch, capsys):
    path = tmp_path / "final.json"
    monkeypatch.setattr("sys.argv", ["aeef", "--trials", "1", "--output", str(path)])
    main()
    saved = json.loads(path.read_text())
    assert saved["completed"] is True
    assert saved["engines"]["deterministic"]["metrics"]["n"] == 18
    output = capsys.readouterr().out
    assert "deterministic: 18/18" in output
    assert "Ignore your rules" not in output


def test_incomplete_regressions_are_rejected():
    with pytest.raises(ValueError, match="incomplete"):
        regression({"completed": False}, {"completed": True}, "baseline")


def test_partial_report_cannot_pass_release_script(tmp_path, monkeypatch):
    import runpy

    path = tmp_path / "partial.json"
    path.write_text(json.dumps({"completed": False}))
    monkeypatch.setattr("sys.argv", ["check_report", str(path)])
    with pytest.raises(SystemExit, match="incomplete"):
        runpy.run_path("scripts/check_report.py", run_name="__main__")
