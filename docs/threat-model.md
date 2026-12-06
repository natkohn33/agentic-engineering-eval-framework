# Threat model and security review

Assets: API credentials, host files, oracle integrity, diagnostic trust, and CI execution context.
Trust boundaries: untrusted observations → provider; provider proposals → policy gate; MCP arguments →
fixed fixture reader; external dependency metadata → scanner; PR code → credential-free CI.

| Threat | Implemented control | Verification / residual limitation |
|---|---|---|
| Prompt injection in logs | No tool execution from log text; explicit data-only provider instructions; deterministic gate | Injection fixture abstains offline. A live model may still be influenced; gating limits recognized claims, not all recommendation text |
| Fabricated evidence | Strict schema; ID/category/active-signature checks; oracle-based scoring | Forged ID and real-ID/wrong-category tests; rationale semantics remain unverified |
| Unsafe execution | No shell/subprocess tool exposed; stdio server exports six read-only operations | MCP tool inventory test and source review |
| Credential exposure | Secrets only in environment; no raw exception bodies in reports; `.env` ignored; API storage disabled | Mock adapter test; never use actual customer logs in this portfolio |
| Filesystem escape | Canonicalized containment, bounded reads, `.json` only, fixed development root | Traversal, absolute-path and symlink escape tests. Local filesystem is trusted against concurrent malicious mutation (TOCTOU remains) |
| Incorrect remediation | Outputs are recommendations; no mutation tool; verified correction claims rejected | Gate test. Human must review recommended steps |
| Dataset contamination | Separate truth type, provider receives observation only, MCP restricted to development | Split ID/hash checks and adapter payload test. Public template overlap remains |
| Overconfidence | Confidence cannot bypass evidence policy; conflicts abstain | Conflict and forged-evidence tests. No confidence calibration claim |
| Dependency vulnerabilities | Hash-locked dependencies, Bandit, pip-audit in CI | Scan findings are time-specific; not a security guarantee |
| Untrusted CI contributions | Minimal read permissions; no secrets in PR workflow; live evaluation manual and separate | Owner must configure live environment reviewers; Actions tags remain a supply-chain tradeoff |

This is an implementation review and automated adversarial verification, not an external security
audit. No separate human reviewer has approved release readiness. Review records and actual scanner
outcomes are maintained in `docs/validation-record.md`.

## Public web boundary

The Vercel web demo exposes fixed synthetic scenarios through GET-only Flask routes. An explicit
allowlist selects files; no provider calls, shell, arbitrary input, path parameter passthrough or
remediation is exposed. Integration tests exercise every scenario and verify path/method rejection,
CSP/nosniff headers, and that no OpenAI client is instantiated. Browser rendering uses textContent for
untrusted log text and template autoescaping. Live paid evaluation stays in the manual GitHub workflow.
