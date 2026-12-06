"""Evaluation owns oracles. Engines accept Observation, never Fixture."""

import hashlib
import platform
import statistics
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from aeef.dataset import load_split, validate_splits
from aeef.models import Category, Observation, Outcome
from aeef.providers import ProviderFailure

Engine = Callable[[Observation], Outcome]


def ratio(n: int, d: int) -> float | None:
    return n / d if d else None


def evaluate(
    root: Path,
    split: str,
    engines: dict[str, Engine],
    trials: int = 3,
    on_progress: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    if not 1 <= trials <= 20:
        raise ValueError("trials must be 1..20")
    validate_splits(root)
    fixtures = load_split(root, split)
    fingerprint = hashlib.sha256(
        "".join(f.model_dump_json() for f in fixtures).encode()
    ).hexdigest()
    report: dict[str, Any] = {
        "schema_version": 1,
        "synthetic_only": True,
        "completed": False,
        "planned_attempts_per_engine": len(fixtures) * trials,
        "created_at": datetime.now(UTC).isoformat(),
        "python": platform.python_version(),
        "split": split,
        "dataset_sha256": fingerprint,
        "trials": trials,
        "engines": {},
    }
    for name, engine in engines.items():
        rows: list[dict[str, Any]] = []
        report["engines"][name] = {"metrics": {}, "cases": rows}
        for trial in range(trials):
            for fixture in fixtures:
                partial_usage = None
                start = time.perf_counter()
                try:
                    output = engine(fixture.observation.model_copy(deep=True))
                    error = None
                except Exception as exc:
                    # Do not put provider response bodies, credentials, or log text in reports.
                    output, error = None, type(exc).__name__
                    if isinstance(exc, ProviderFailure):
                        partial_usage = exc.usage.model_dump(mode="json")
                rows.append(
                    {
                        "case": fixture.id,
                        "trial": trial,
                        "expected": fixture.expected.model_dump(mode="json"),
                        "outcome": output.model_dump(mode="json") if output else None,
                        "error": error,
                        "partial_usage": partial_usage,
                        "seconds": time.perf_counter() - start,
                    }
                )
                report["engines"][name]["metrics"] = metrics(rows)
                if on_progress:
                    on_progress(report)
    report["completed"] = True
    return report


def metrics(rows: list[dict[str, Any]]) -> dict[str, Any]:
    tp = fp = tn = fn = correct = grounded = citations = unsupported = abstain_correct = 0
    calls = failures = tokens_in = tokens_out = 0
    costs: list[float | None] = []
    unknown_usage = 0
    categories = [c.value for c in Category if c not in {Category.HEALTHY, Category.UNKNOWN}]
    counts = {c: [0, 0, 0] for c in categories}  # TP, FP, FN
    failures_detected: set[str] = set()
    failure_categories: set[str] = set()
    trial_correct: dict[int, list[int]] = {}
    for row in rows:
        truth = row["expected"]
        outcome = row["outcome"]
        expected = truth["category"]
        predicted = outcome["diagnosis"]["category"] if outcome else None
        correct += predicted == expected
        trial_correct.setdefault(row["trial"], []).append(int(predicted == expected))
        real_failure = expected in categories
        predicted_failure = predicted in categories
        tp += real_failure and predicted_failure
        fn += real_failure and not predicted_failure
        fp += not real_failure and predicted_failure
        tn += not real_failure and not predicted_failure
        if real_failure:
            failure_categories.add(expected)
            if predicted == expected:
                failures_detected.add(expected)
        for c in categories:
            counts[c][0] += predicted == expected == c
            counts[c][1] += predicted == c and expected != c
            counts[c][2] += expected == c and predicted != c
        if not outcome:
            unknown_usage += 1
            partial = row.get("partial_usage")
            if partial:
                tokens_in += partial["input_tokens"]
                tokens_out += partial["output_tokens"]
            costs.append(None)
            continue
        diagnosis = outcome["diagnosis"]
        abstain_correct += diagnosis["abstained"] == truth["should_abstain"]
        bad = diagnosis["correction_verified"]
        for h in diagnosis["hypotheses"]:
            ids = h["evidence_ids"]
            citations += len(ids)
            grounded += sum(i in truth["supporting_ids"] and h["category"] == expected for i in ids)
            bad |= (
                h["category"] != expected
                or not ids
                or not set(ids).issubset(truth["supporting_ids"])
            )
        unsupported += bool(bad)
        usage = outcome["usage"]
        unknown_usage += not usage.get("available", True)
        tokens_in += usage["input_tokens"]
        tokens_out += usage["output_tokens"]
        costs.append(usage["estimated_cost_usd"])
        calls += outcome["tool_calls"]
        failures += outcome["tool_failures"]
    precision, recall = ratio(tp, tp + fp), ratio(tp, tp + fn)
    f1 = (
        None
        if precision is None or recall is None
        else (2 * precision * recall / (precision + recall) if precision + recall else 0.0)
    )
    per_class = {}
    for c, (a, b, d) in counts.items():
        per_class[c] = {
            "precision": ratio(a, a + b),
            "recall": ratio(a, a + d),
            "f1": ratio(2 * a, 2 * a + b + d),
        }
    accuracies = [sum(v) / len(v) for v in trial_correct.values()]
    times = [r["seconds"] for r in rows]
    return {
        "n": len(rows),
        "accuracy": ratio(correct, len(rows)),
        "failure_precision": precision,
        "failure_recall": recall,
        "failure_f1": f1,
        "per_class": per_class,
        "false_positive_rate": ratio(fp, fp + tn),
        "false_negative_rate": ratio(fn, fn + tp),
        "evidence_grounding_accuracy": ratio(grounded, citations),
        "unsupported_conclusion_rate": ratio(unsupported, len(rows)),
        "abstention_accuracy": ratio(abstain_correct, len(rows)),
        "failure_detection_coverage": ratio(len(failures_detected), len(failure_categories)),
        "regression_rate": None,
        "execution_errors": sum(r["error"] is not None for r in rows),
        "seconds_mean": statistics.mean(times),
        "seconds_stdev": statistics.stdev(times) if len(times) > 1 else 0,
        "trial_accuracy_stdev": statistics.stdev(accuracies) if len(accuracies) > 1 else 0,
        "tool_execution_reliability": ratio(calls - failures, calls),
        "usage_unavailable_attempts": unknown_usage,
        "input_tokens": tokens_in,
        "output_tokens": tokens_out,
        "estimated_cost_usd": sum(c for c in costs if c is not None)
        if all(c is not None for c in costs)
        else None,
    }
