"""Evidence gate independent of natural-language rationale and model confidence."""

from aeef.diagnostics import abstain, supported
from aeef.models import Category, Diagnosis, Hypothesis, Observation, Outcome, Usage
from aeef.providers import Provider, ProviderFailure


def valid_hypothesis(observation: Observation, hypothesis: Hypothesis) -> bool:
    available = set(supported(observation, hypothesis.category))
    return bool(hypothesis.evidence_ids) and set(hypothesis.evidence_ids).issubset(available)


def gate(observation: Observation, proposal: Diagnosis) -> Outcome:
    accepted = [h for h in proposal.hypotheses if valid_hypothesis(observation, h)]
    rejected = len(proposal.hypotheses) - len(accepted)
    active_categories = {c for c in Category if c != Category.UNKNOWN and supported(observation, c)}
    if (
        proposal.correction_verified
        or proposal.abstained
        or len(active_categories) != 1
        or not accepted
        or accepted[0].category != proposal.category
    ):
        result = abstain("Proposal rejected: insufficient, conflicting, or unsupported evidence.")
    else:
        result = proposal.model_copy(update={"hypotheses": accepted, "correction_verified": False})
    return Outcome(diagnosis=result, tool_calls=1, rejected_hypotheses=rejected)


def validated_agent(observation: Observation, provider: Provider) -> Outcome:
    initial = provider.diagnose(observation)
    try:
        challenged = provider.diagnose(observation, initial.diagnosis)
    except Exception as exc:
        known = exc.usage if isinstance(exc, ProviderFailure) else Usage()
        raise ProviderFailure(
            Usage(
                available=False,
                input_tokens=initial.usage.input_tokens + known.input_tokens,
                output_tokens=initial.usage.output_tokens + known.output_tokens,
            )
        ) from None
    result = gate(observation, challenged.diagnosis)
    a, b = initial.usage, challenged.usage
    cost = (
        None
        if a.estimated_cost_usd is None or b.estimated_cost_usd is None
        else (a.estimated_cost_usd + b.estimated_cost_usd)
    )
    return result.model_copy(
        update={
            "usage": Usage(
                available=a.available and b.available,
                input_tokens=a.input_tokens + b.input_tokens,
                output_tokens=a.output_tokens + b.output_tokens,
                estimated_cost_usd=cost,
            )
        }
    )
