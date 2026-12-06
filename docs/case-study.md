# Technical case study

The problem is deciding whether an agent's plausible diagnosis should advance an engineering task.
A synthetic device-runtime corpus makes that decision inspectable without proprietary hardware data.

A deterministic classifier provides the floor: recognized active signals yield explicit categories;
unknown or conflicting signals lead to abstention. A provider protocol adds structured reasoning,
ranked hypotheses, missing information and next experiments. The enhanced workflow challenges the
initial proposal and applies a deterministic evidence gate. The agent cannot authorize remediation.

The central tradeoff is visible on novel prose-only failures: policy-based validation can reject a
correct semantic inference. That is a deliberate coverage cost, not proof that more agents improve
accuracy. The first live run scored 85.19% for unvalidated reasoning and 77.78% after validation, compared with
88.89% for rules. The gate reduced unsupported outputs under the declared metric to zero but abstained
on healthy cases. The added calls did not improve exact-category accuracy on this corpus. See the
raw live report for per-case outcomes and timing.

Developer productivity is supported by reusable review/triage skills, a bounded MCP interface and
credential-free CI. Correctness is supported by independently authored expectations, adversarial tests
and per-case reports. Tool reuse can reduce repeated integration work, but no developer time saving
has been measured. Compare wall time, token usage, cost and error rates before adopting the workflow.
