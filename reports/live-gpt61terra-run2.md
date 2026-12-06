# Synthetic diagnostic evaluation

Dataset SHA-256: `035017fd8861dce00841419b0d5e74b3baca28a3c05aeaa7b1b0934fb7a8f945`

| Engine | Accuracy | Failure F1 | Unsupported rate | Errors | Mean seconds |
|---|---:|---:|---:|---:|---:|
| deterministic | 0.8889 | 0.9166666666666666 | 0.0 | 0 | 0.000044 |
| llm | 0.8519 | 0.9230769230769231 | 1.0 | 0 | 5.869980 |
| validated_llm | 0.7778 | 0.9166666666666666 | 0.0 | 0 | 11.435755 |

Timings are local wall-clock observations, not hardware benchmarks.
Null metrics mean unavailable or no applicable denominator.
No live LLM performance is inferred from offline tests.

## Interpretation

Run [47584662890, attempt 2](https://github.com/natkohn33/agentic-engineering-eval-framework/actions/runs/47584662890/attempts/2) executed all three approaches using `gpt-6.1-terra` on the same 18 cases across three trials. All 162 classification attempts completed without execution errors. The two AI approaches made 162 provider calls in total.

The baseline classified 48/54 correctly, unvalidated reasoning 46/54, and validated reasoning 42/54. The LLM recovered the novel DMA cases but classified conflicting signals as PCIe failures. The validated workflow abstained on both healthy cases and both novel failure cases in every trial. No AI accuracy improvement is demonstrated.

The unvalidated unsupported-conclusion rate is 100% under the predeclared metric, which scores every ranked hypothesis, including exploratory `unknown` alternatives. This is not a claim that every top diagnosis was fabricated. The validated outputs had zero unsupported conclusions and 100% evidence grounding under the oracle, at a substantial coverage and latency cost.

Recorded tokens: LLM 23,214 input / 22,429 output; enhanced workflow 57,418 input / 45,940 output. Original cost fields remain null because pricing was not supplied to that run. At the published standard uncached text rates of $1 input / $5 output per million tokens, a separate estimate is $0.422477, not an invoice; cache, region, service tier and billing adjustments can differ. Pricing source: https://developers.openai.com/api/docs/models/gpt-6.1-terra (checked December 5, 2026, America/Chicago).

The raw report retains the original code revision, prompt/source/lock hashes and API usage. Metrics were independently recomputed from per-case records and expected outputs checked against the fixtures. No labels, thresholds or classification policies were retuned after viewing these results. This small public synthetic corpus has template overlap and supports no real hardware or statistical generalization claim.
