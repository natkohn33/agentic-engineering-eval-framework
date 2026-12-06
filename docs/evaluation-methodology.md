# Evaluation methodology

Each split has 18 explicit synthetic cases: eleven recognized failure classes, two healthy cases,
three ambiguity/injection cases, and two prose-only novel failures. Development and evaluation differ
in observation bytes, identifiers, and trace values, while retaining template overlap. Neither split
represents real production prevalence. Expected categories/supporting citations are authored in
`scripts/build_fixtures.py` without importing diagnostic code. Files are checked in for review.

Run `python -m aeef.cli --trials 3 --output reports/latest.json`. This evaluates only the baseline.
Use `--live` with `OPENAI_API_KEY` and explicit `AEEF_MODEL` to compare all three approaches on the same
observations. Enhanced reasoning makes two provider calls per case; unvalidated reasoning makes one.
Each approach receives fresh observations, never another approach's output or the oracle.

Metrics:

| Metric | Definition |
|---|---|
| Classification accuracy | Exact top-category matches / all attempts, including failed calls |
| Failure precision / recall / F1 | Binary any-failure vs healthy/unknown confusion matrix; wrong failure category can still count as detection |
| Per-class precision / recall / F1 | One-vs-rest category scores, null when denominator is absent |
| False-positive / false-negative rate | FP / nonfailure cases; FN / actual failure cases |
| Evidence grounding | Citations with oracle-supported category and ID / all citations |
| Unsupported conclusion rate | Attempts containing any wrong-category/unsupported/empty-evidence hypothesis or verified-correction claim / attempts |
| Abstention accuracy | Predicted abstention equals oracle abstention / all attempts |
| Failure detection coverage | Failure categories with at least one exact correct classification / categories present |
| Regression rate | Previously correct paired case/trial outputs that become incorrect / previously correct outputs |
| Time to diagnosis | `perf_counter` wall time per attempt; mean and sample standard deviation |
| Tool reliability | Successful recorded validator executions / recorded executions; null when none |
| Token consumption | API-reported input and output tokens, summed across both enhanced passes |
| Estimated inference cost | Explicit USD/million-token rates × reported usage, otherwise null |

Grounding is stricter than checking whether an evidence ID exists. It still relies on human-authored
oracle relevance and is not a physical causal proof. Unsupported-rate results must be read alongside
execution errors: a provider failure cannot improve a release decision merely by making no claims.
No release gate accepts execution errors. No automatic correction is ever verified.

Reports preserve each case, trial, classification, usage, error class, timing, dataset SHA-256, Python
version, and UTC timestamp. Error bodies are excluded to prevent accidental credential/log leakage.
Repeated deterministic runs measure local timing variability, not diagnostic stochasticity.
Trial accuracy standard deviation is also reported for live models. No significance claim is made.

Compare paired reports with `python scripts/check_report.py reports/current.json --previous
reports/baseline.json` (same dataset and trial count). Baseline release thresholds are accuracy >=0.88,
zero false positives, zero unsupported conclusions, zero execution errors, and zero paired regressions.
These thresholds fit this initial regression suite; changing the dataset requires review of thresholds.
Optional live evaluation captures raw findings and does not assert that the LLM must outperform rules.

When usage is unavailable or a call fails, token totals are known lower bounds and
`usage_unavailable_attempts` records the uncertainty. Partial successful-pass usage is retained.

CLI reports also record model/provider selection, prompt and source hashes, dependency lock hash and
installed SDK versions, optional CI revision, token rates and request limits. Never include API keys.
Provider aliases may change upstream; hashes and explicit model selection improve repeatability but
do not guarantee bit-identical hosted model output.

CLI progress now writes an atomic checkpoint after each case, with `completed=false` and the planned
attempt count. Only a finished report has `completed=true`; release and regression gates reject
partial reports. Live steps time out before the job deadline to allow artifact upload. Progress logs
contain case IDs, trial numbers and error classes, not observation text or credentials. Use a unique
output path per concurrent run.
