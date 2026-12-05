"""Baseline rules over structured simulator signals; never execute log text."""

from aeef.models import Category, Diagnosis, Hypothesis, Observation, Outcome

SIGNATURES = {
    "BOOT_FAIL": Category.INIT,
    "ALLOC_FAIL": Category.MEMORY,
    "DEADLINE": Category.TIMEOUT,
    "ABI_MISMATCH": Category.COMPATIBILITY,
    "AER_FATAL": Category.PCIE,
    "DMA_FAULT": Category.DMA,
    "THERMAL_LIMIT": Category.THERMAL,
    "LINK_LOST": Category.COMMUNICATION,
    "QUEUE_FULL": Category.RESOURCE,
    "RESET_UNEXPECTED": Category.RESET,
    "FLAPPING": Category.INTERMITTENT,
    "SELFTEST_PASS": Category.HEALTHY,
}


def supported(observation: Observation, category: Category) -> list[str]:
    """Conservative policy support, not proof of a physical root cause."""
    failures = [e for e in observation.events if e.active and e.level == "ERROR"]
    if category == Category.HEALTHY and failures:
        return []
    return [
        e.id
        for e in observation.events
        if e.active
        and SIGNATURES.get(e.code) == category
        and (e.level == "ERROR" or category == Category.HEALTHY)
    ]


def abstain(reason: str) -> Diagnosis:
    return Diagnosis(
        category=Category.UNKNOWN,
        hypotheses=[],
        missing_information=[reason],
        next_steps=["Collect a correlated device self-test and host trace."],
        abstained=True,
    )


def baseline(observation: Observation) -> Outcome:
    matches = [(c, supported(observation, c)) for c in Category if c != Category.UNKNOWN]
    matches = [(c, ids) for c, ids in matches if ids]
    if len(matches) != 1:
        return Outcome(diagnosis=abstain("No unique active signature; evidence may conflict."))
    category, ids = matches[0]
    return Outcome(
        diagnosis=Diagnosis(
            category=category,
            hypotheses=[
                Hypothesis(
                    category=category,
                    evidence_ids=ids,
                    rationale="Active simulator signature matched policy.",
                    confidence=0.8,
                )
            ],
            missing_information=["Physical root cause is not established by a signature."],
            next_steps=["Confirm with a controlled reproducer before remediation."],
            abstained=False,
        )
    )
