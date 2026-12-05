from copy import deepcopy
from pathlib import Path

import pytest

from aeef.diagnostics import baseline
from aeef.evaluation import evaluate
from aeef.reporting import regression


def test_paired_regression_and_dataset_guard():
    a = evaluate(Path("fixtures"), "evaluation", {"baseline": baseline}, 1)
    b = deepcopy(a)
    assert regression(a, b, "baseline") == 0
    row = next(
        r
        for r in b["engines"]["baseline"]["cases"]
        if r["outcome"]["diagnosis"]["category"] == r["expected"]["category"]
    )
    row["outcome"] = None
    assert regression(a, b, "baseline") > 0
    b["dataset_sha256"] = "different"
    with pytest.raises(ValueError):
        regression(a, b, "baseline")
