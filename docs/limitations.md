# Known limitations and remaining work

- Synthetic signal interpretation is not accelerator firmware, kernel development or real hardware validation.
- Eighteen evaluation cases with template overlap are a regression corpus, not an independent benchmark.
- Baseline and validation share a signature policy, creating correlated errors and conservative false negatives.
- Recommendations and rationale are free text. The gate validates classification support, not every sentence.
- Traces and configuration are available to the LLM and MCP but baseline classification uses event signals.
- The workflow uses a fixed two-pass reasoning sequence and one approved validator, not open-ended tool planning.
- Live provider performance, latency, usage and costs remain unmeasured until an authorized API run occurs.
- Mock adapter tests verify orchestration and failure handling; they cannot establish provider compatibility live.
- The local filesystem is trusted against malicious concurrent writers; file checks have a TOCTOU boundary.
- MCP operates from a source checkout with development fixtures; a standalone wheel does not bundle fixtures.
- No independent human security/architecture review has been completed. There is no release claim.

Next work: external fixture authorship, private held-out corpus, confidence calibration, richer causal
trace/config checks, additional provider adapters, budget enforcement, pinned action SHAs, immutable
fixture descriptors, hardware lab integration under a separately reviewed trust model.
