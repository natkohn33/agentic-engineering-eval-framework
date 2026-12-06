"""Fail release gates on errors, unsupported conclusions, or baseline regressions."""

import argparse
import json
from pathlib import Path

from aeef.reporting import markdown, regression

parser = argparse.ArgumentParser()
parser.add_argument("report", type=Path)
parser.add_argument("--previous", type=Path)
args = parser.parse_args()
report = json.loads(args.report.read_text())
if report.get("completed", True) is not True:
    raise SystemExit("incomplete evaluation cannot pass release gates")
for engine, result in report["engines"].items():
    metrics = result["metrics"]
    if engine == "deterministic":
        if metrics["accuracy"] < 0.88 or metrics["false_positive_rate"] != 0:
            raise SystemExit("baseline accuracy/false-positive gate failed")
    if metrics["execution_errors"] or metrics["unsupported_conclusion_rate"] != 0:
        raise SystemExit(f"{engine}: execution or evidence gate failed")
    if args.previous:
        rate = regression(json.loads(args.previous.read_text()), report, engine)
        metrics["regression_rate"] = rate
        if rate is not None and rate > 0:
            raise SystemExit(f"{engine}: paired regression gate failed")
args.report.write_text(json.dumps(report, indent=2) + "\n")
args.report.with_suffix(".md").write_text(markdown(report))
print("Release metric gates passed")
