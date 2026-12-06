import argparse
import json
import tempfile
from pathlib import Path
from typing import Any

from aeef.diagnostics import baseline
from aeef.evaluation import Engine, evaluate
from aeef.provenance import configuration
from aeef.providers import configured_provider
from aeef.validation import validated_agent


def write_checkpoint(path: Path, report: dict[str, Any]) -> None:
    """Atomically replace a report, keeping the previous valid JSON on interrupted writes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        prefix=path.name + ".",
        suffix=".tmp",
        delete=False,
    ) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(json.dumps(report, indent=2) + "\n")
            stream.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Synthetic accelerator diagnostic evaluation")
    parser.add_argument("--fixtures", type=Path, default=Path("fixtures"))
    parser.add_argument("--split", choices=["development", "evaluation"], default="evaluation")
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--live", action="store_true", help="Makes paid provider requests")
    parser.add_argument("--output", type=Path, default=Path("reports/latest.json"))
    parser.add_argument("--input-rate", type=float, help="USD per million input tokens")
    parser.add_argument("--output-rate", type=float, help="USD per million output tokens")
    args = parser.parse_args()
    engines: dict[str, Engine] = {"deterministic": baseline}
    if args.live:
        provider = configured_provider(args.input_rate, args.output_rate)
        engines.update(
            {"llm": provider.diagnose, "validated_llm": lambda obs: validated_agent(obs, provider)}
        )
    settings = configuration(args.live, args.input_rate, args.output_rate)

    def progress(current: dict[str, Any]) -> None:
        current["run_configuration"] = settings
        write_checkpoint(args.output, current)
        name, engine = list(current["engines"].items())[-1]
        row = engine["cases"][-1]
        status = row["error"] or "finished"
        print(
            f"{name}: {len(engine['cases'])}/{current['planned_attempts_per_engine']} "
            f"case={row['case']} trial={row['trial'] + 1} status={status}",
            flush=True,
        )

    report = evaluate(args.fixtures, args.split, engines, args.trials, on_progress=progress)
    report["run_configuration"] = settings
    write_checkpoint(args.output, report)
    if any(v["metrics"]["execution_errors"] for v in report["engines"].values()):
        raise SystemExit("evaluation contains execution errors; inspect report")
    print(f"Wrote {args.output}; live={args.live}")


if __name__ == "__main__":
    main()
