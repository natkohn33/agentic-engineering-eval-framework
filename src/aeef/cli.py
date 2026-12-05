import argparse
import json
from pathlib import Path

from aeef.diagnostics import baseline
from aeef.evaluation import Engine, evaluate
from aeef.provenance import configuration
from aeef.providers import configured_provider
from aeef.validation import validated_agent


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
    report = evaluate(args.fixtures, args.split, engines, args.trials)
    report["run_configuration"] = configuration(args.live, args.input_rate, args.output_rate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    if any(v["metrics"]["execution_errors"] for v in report["engines"].values()):
        raise SystemExit("evaluation contains execution errors; inspect report")
    print(f"Wrote {args.output}; live={args.live}")


if __name__ == "__main__":
    main()
