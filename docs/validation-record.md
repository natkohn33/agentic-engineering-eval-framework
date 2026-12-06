# Validation record

Date: December 5, 2026. Environment: macOS ARM64, Python 3.12.14.

## Executed evidence

- Ruff lint and format checks: passed.
- Strict mypy over all eleven source modules: passed.
- Pytest: 25 tests passed, including a real official-SDK MCP stdio handshake and tool calls.
- Bandit source scan: passed with no findings.
- pip-audit against the hash lock: no known vulnerabilities reported at execution time.
- Baseline: 18 evaluation cases × 3 trials; accuracy 16/18, failure F1 0.9167, zero false positives,
  zero unsupported conclusions, zero execution errors.
- Second paired baseline run: zero regressions against the same dataset and trial keys.
- Raw measured outputs: `reports/baseline.json` and `reports/verification.json`; Markdown summaries alongside.

## Independent agent review

A separate review agent used the shared architecture/security/documentation procedures and reproduced:

| Finding | Correction | Regression evidence |
|---|---|---|
| Mutable nested observations could contaminate later engines | Deep-copy observations before every invocation | Mutating engine followed by baseline retains 16/18 accuracy |
| Failed second pass discarded incurred first-pass tokens | Carry known partial usage through a sanitized ProviderFailure | 18 failed cases preserve 1800 input / 360 output known tokens |
| Negative/nonfinite trace values accepted | Finite nonnegative duration constraints | Parameterized negative/NaN/infinity rejection |
| Missing API usage looked like measured zero | Explicit usage availability and unknown-attempt count | Missing provider usage test |
| Live report provenance was incomplete | Record model, prompt/source/lock hashes, SDK versions and request settings | Non-secret configuration test |
| CLI could not supply pricing | Explicit input/output USD-per-million flags | Adapter cost arithmetic mock test |

This is independent agent review plus deterministic verification, not a human audit. The reviewer ran
18 earlier tests; the final 25-test offline run included the corrections. At that initial checkpoint, no live
benchmark had been executed because credentials were not yet configured. The subsequent authorized
live run is recorded below. No model improvement is claimed.

## Release status

Implementation is suitable for a portfolio review candidate after CI verification. It is not a
hardware-ready release. GitHub CI and merge state must be checked on the actual PR head; this local
record alone does not establish remote CI success. Branch protection and live-environment reviewers
are owner-controlled settings, not configured by this implementation.

## Live validation follow-up

The updated GitHub secret authenticated successfully. Attempt 2 of workflow run 47584662890 completed
on December 5, 2026 (America/Chicago), using gpt-6.1-terra at source revision
5c890a909a85ca7159ba359d5f62898819efea10. All three approaches produced 54 outcomes each with zero
execution errors. Exact accuracy: deterministic 88.89%, LLM 85.19%, validated LLM 77.78%. The raw report
and detailed interpretation are in reports/live-gpt61terra-run2.json and its Markdown companion.
Source hash, all case/trial keys, expected outcomes and all metrics were recomputed/verified before
publication. No live results are attributed to the later checkpoint implementation without rerunning.

A follow-up adds per-case progress and atomic incomplete-report checkpoints after the live run
exposed the absence of intermediate visibility. Incomplete reports cannot pass release/regression
gates; the live evaluation step times out before the overall job to leave time for upload.

Checkpoint follow-up verification: 29 offline tests passed, including MCP stdio, interruption recovery,
progress output, and rejection of incomplete release/regression evidence. Ruff, formatting, strict
mypy, Bandit and pip-audit passed. The current baseline report passed its paired regression gate.

## Vercel entry-point correction

Added a real Flask WSGI entry point, explicit Vercel configuration, fixed development-scenario routes,
and recorded benchmark viewer. All public diagnostic actions use the deterministic engine and need
no API key. Local verification: 32 tests pass, including every scenario and path/method restrictions;
lint, formatting, strict types, Bandit, dependency audit and the paired baseline gate pass. Browser
checks confirm a real boot diagnosis and abstention on conflicting evidence, plus mobile layout.
Deployment success must be confirmed from the Vercel preview and production URL after publication.
