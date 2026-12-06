"""Paired regression comparison and human-readable measured reports."""

from typing import Any


def regression(previous: dict[str, Any], current: dict[str, Any], engine: str) -> float | None:
    if not previous.get("completed", True) or not current.get("completed", True):
        raise ValueError("cannot compare incomplete evaluations")
    if previous["dataset_sha256"] != current["dataset_sha256"]:
        raise ValueError("cannot compare different datasets")

    def results(report: dict[str, Any]) -> dict[tuple[str, int], bool]:
        return {
            (r["case"], r["trial"]): bool(
                r["outcome"] and r["outcome"]["diagnosis"]["category"] == r["expected"]["category"]
            )
            for r in report["engines"][engine]["cases"]
        }

    before, after = results(previous), results(current)
    if before.keys() != after.keys():
        raise ValueError("paired cases and trial counts must match")
    eligible = [key for key in before if before[key]]
    return sum(not after[k] for k in eligible) / len(eligible) if eligible else None


def markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Synthetic diagnostic evaluation",
        "",
        f"Dataset SHA-256: `{report['dataset_sha256']}`",
        "",
        "| Engine | Accuracy | Failure F1 | Unsupported rate | Errors | Mean seconds |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for engine, result in report["engines"].items():
        m = result["metrics"]
        lines.append(
            f"| {engine} | {m['accuracy']:.4f} | {m['failure_f1']} | "
            f"{m['unsupported_conclusion_rate']} | {m['execution_errors']} | "
            f"{m['seconds_mean']:.6f} |"
        )
    lines.extend(
        [
            "",
            "Timings are local wall-clock observations, not hardware benchmarks.",
            "Null metrics mean unavailable or no applicable denominator.",
            "No live LLM performance is inferred from offline tests.",
            "",
        ]
    )
    return "\n".join(lines)
