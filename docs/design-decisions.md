# Architecture decision records

## ADR 001 — Bounded synthetic domain
Accepted. Model signal classes and ambiguity rather than emulating a particular accelerator.
Tradeoff: reproducible failure triage is demonstrable; firmware/kernel competence is not established.

## ADR 002 — Deterministic gate after reasoning
Accepted. Confidence and persuasive prose are not advancement evidence. The gate admits only
allowlisted active signatures with valid citations and no competing recognized failure class.
Tradeoff: unfamiliar but correctly inferred failures will be rejected. This is visible in the dataset.

## ADR 003 — Separate oracle schema and observation interface
Accepted. The harness alone owns labels. Expected outcomes are authored in scenario specifications,
not derived by running the classifier. Keep development and evaluation IDs/hashes distinct.
Tradeoff: both splits were authored in this project and share templates. This is a public regression
split, not a statistically independent blind benchmark. Future external authors must add a private test.

## ADR 004 — In-process tool use plus MCP transport
Accepted. The enhanced agent calls the same pure evidence policy exported through MCP. Test the
stdio protocol separately, keeping serialization failures distinct from diagnostic failures.
Tradeoff: this is orchestrated agentic reasoning, not an unconstrained autonomous tool-selection agent.

## ADR 005 — Pin official MCP SDK v1 family
Accepted. Constrain `mcp<2` and lock the tested release. The v1 FastMCP stdio client/server contract is
covered by an integration test. Upgrade to v2 in a dedicated compatibility PR, not silently.

## ADR 006 — No default live evaluation
Accepted. Offline CI uses no paid credentials. Explicit model selection and `--live` are required.
Live workflow uses an environment where the repository owner should configure reviewer approval and
spending controls. No cost estimate is published without user-supplied token rates.

## ADR 007 — A bounded WSGI web entry point for Vercel
Accepted after Vercel's Python auto-detection failed with PYTHON_ENTRYPOINT_NOT_FOUND. Export the
Flask app through root app.py and declare tool.vercel.entrypoint and framework explicitly. The public
surface runs the existing deterministic classifier on 16 allowlisted development fixtures and shows
measured live-run metrics. It exposes no paid provider, arbitrary payload/path, shell, MCP transport,
repair, or evaluation execution route. Serve native HTML/CSS/JS rather than add an unrelated JS build.
Package templates with the Python application; explicitly include development fixtures and the fixed
report in the Vercel bundle. Hash-lock runtime dependencies separately from development tools.

## ADR 008 — Static Netlify walkthrough
Accepted. Netlify serves a static export of the 16 fixed development scenarios and baseline outputs.
The export invokes the existing Python engine at build time and publishes observation-only JSON,
never fixture truth or evaluation inputs. The UI explicitly labels saved diagnoses; it does not
claim a request-time Python execution. Relative deployment prefixes are validated and applied to
all assets and JSON requests. Vercel retains the request-time Flask version. Failure scenario:
a subpath deployment must not fetch the portfolio root's assets or silently present SPA HTML as JSON.
Adversarial counterexample: an injection fixture remains text, with no dynamic HTML or tool execution.
