from pathlib import Path

import pytest

from aeef.diagnostics import baseline
from aeef.evaluation import evaluate, metrics


def test_baseline_release_threshold():
    report = evaluate(Path("fixtures"), "evaluation", {"baseline": baseline}, 2)
    m = report["engines"]["baseline"]["metrics"]
    assert m["accuracy"] >= 0.88
    assert m["false_positive_rate"] == 0
    assert m["unsupported_conclusion_rate"] == 0
    assert m["execution_errors"] == 0
    assert m["n"] == 36


def test_metrics_on_known_confusion_matrix():
    rows = []
    for predicted, expected in [
        ("runtime_timeout", "runtime_timeout"),
        ("dma_failure", "healthy"),
        ("unknown", "dma_failure"),
        ("healthy", "healthy"),
    ]:
        rows.append(
            {
                "trial": 0,
                "seconds": 1,
                "error": None,
                "expected": {
                    "category": expected,
                    "supporting_ids": ["e1"],
                    "should_abstain": False,
                },
                "outcome": {
                    "diagnosis": {
                        "category": predicted,
                        "hypotheses": [],
                        "abstained": predicted == "unknown",
                        "correction_verified": False,
                    },
                    "usage": {"input_tokens": 0, "output_tokens": 0, "estimated_cost_usd": None},
                    "tool_calls": 0,
                    "tool_failures": 0,
                },
            }
        )
    result = metrics(rows)
    assert result["accuracy"] == 0.5
    assert result["failure_precision"] == 0.5
    assert result["failure_recall"] == 0.5
    assert result["false_positive_rate"] == 0.5
    assert result["failure_f1"] == 0.5
    assert result["tool_execution_reliability"] is None


@pytest.mark.parametrize("trials", [0, 21])
def test_trial_bounds(trials):
    with pytest.raises(ValueError):
        evaluate(Path("fixtures"), "evaluation", {"baseline": baseline}, trials)
