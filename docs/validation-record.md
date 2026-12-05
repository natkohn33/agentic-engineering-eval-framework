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
18 earlier tests; the final 24-test run includes the corrections. No actual live model benchmark was
executed: `OPENAI_API_KEY` is not configured in this environment. Live compatibility and comparative
accuracy/latency/cost remain unverified. No model improvement is claimed.

## Release status

Implementation is suitable for a portfolio review candidate after CI verification. It is not a
hardware-ready release. GitHub CI and merge state must be checked on the actual PR head; this local
record alone does not establish remote CI success. Branch protection and live-environment reviewers
are owner-controlled settings, not configured by this implementation.
