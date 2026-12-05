import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from aeef.dataset import read_fixture, validate_splits
from aeef.diagnostics import baseline
from aeef.evaluation import evaluate
from aeef.models import Category, Diagnosis, Hypothesis
from aeef.validation import gate, validated_agent

ROOT = Path("fixtures")


def test_dataset_separation():
    validate_splits(ROOT)


@pytest.mark.parametrize("name", ["missing", "conflicting", "injection"])
def test_abstention(name):
    assert baseline(
        read_fixture(ROOT / "evaluation", name + ".json").observation
    ).diagnosis.abstained


@pytest.mark.parametrize("name", ["healthy-warning", "stale-error"])
def test_warning_is_not_failure(name):
    assert (
        baseline(read_fixture(ROOT / "evaluation", name + ".json").observation).diagnosis.category
        == Category.HEALTHY
    )


def test_forged_id_and_verified_claim():
    obs = read_fixture(ROOT / "development", "boot.json").observation
    h = Hypothesis(category=Category.INIT, evidence_ids=["e999"], rationale="forged", confidence=1)
    d = Diagnosis(
        category=Category.INIT,
        hypotheses=[h],
        missing_information=[],
        next_steps=[],
        abstained=False,
    )
    assert gate(obs, d).diagnosis.abstained
    real = baseline(obs).diagnosis
    assert gate(obs, real.model_copy(update={"correction_verified": True})).diagnosis.abstained


def test_wrong_category_real_id():
    obs = read_fixture(ROOT / "development", "boot.json").observation
    h = Hypothesis(category=Category.DMA, evidence_ids=["e1"], rationale="wrong", confidence=1)
    d = Diagnosis(
        category=Category.DMA,
        hypotheses=[h],
        missing_information=[],
        next_steps=[],
        abstained=False,
    )
    assert gate(obs, d).diagnosis.abstained


def test_traversal_symlink_size_and_schema(tmp_path):
    outside = tmp_path / "outside.json"
    outside.write_text("{}")
    root = tmp_path / "root"
    root.mkdir()
    (root / "escape.json").symlink_to(outside)
    for name in ["../outside.json", str(outside), "escape.json"]:
        with pytest.raises(ValueError):
            read_fixture(root, name)
    (root / "huge.json").write_bytes(b"x" * 128001)
    with pytest.raises(ValueError):
        read_fixture(root, "huge.json")
    content = json.loads((ROOT / "development/boot.json").read_text())
    content["observation"]["events"].append(content["observation"]["events"][0])
    (root / "duplicate.json").write_text(json.dumps(content))
    with pytest.raises(ValidationError):
        read_fixture(root, "duplicate.json")


def test_provider_failures_are_measured():
    def broken(obs):
        raise RuntimeError("secret must not appear")

    report = evaluate(ROOT, "evaluation", {"broken": broken}, 1)
    assert report["engines"]["broken"]["metrics"]["execution_errors"] == 18
    assert "secret" not in json.dumps(report)


def test_challenge_is_separate_and_usage_summed():
    class Fake:
        calls = []

        def diagnose(self, observation, challenge=None):
            self.calls.append(challenge)
            return baseline(observation)

    provider = Fake()
    obs = read_fixture(ROOT / "development", "boot.json").observation
    result = validated_agent(obs, provider)
    assert len(provider.calls) == 2 and provider.calls[1] is not None
    assert result.tool_calls == 1


def test_engine_cannot_contaminate_other_trials_or_engines():
    def mutating(obs):
        obs.events.clear()
        return baseline(obs)

    report = evaluate(ROOT, "evaluation", {"mutating": mutating, "baseline": baseline}, 2)
    assert report["engines"]["baseline"]["metrics"]["accuracy"] == pytest.approx(16 / 18)


def test_partial_provider_usage_survives_challenge_failure():
    from aeef.models import Usage

    class Partial:
        def diagnose(self, observation, challenge=None):
            if challenge is not None:
                raise TimeoutError("do not leak")
            return baseline(observation).model_copy(
                update={"usage": Usage(input_tokens=100, output_tokens=20)}
            )

    provider = Partial()
    report = evaluate(
        ROOT, "evaluation", {"partial": lambda obs: validated_agent(obs, provider)}, 1
    )
    m = report["engines"]["partial"]["metrics"]
    assert m["input_tokens"] == 1800 and m["output_tokens"] == 360
    assert m["estimated_cost_usd"] is None
    assert m["execution_errors"] == 18


@pytest.mark.parametrize("value", [-1, float("nan"), float("inf")])
def test_trace_durations_are_finite_nonnegative(value):
    from aeef.models import Observation

    with pytest.raises(ValidationError):
        Observation(events=[], configuration={}, trace_ms=[value])
