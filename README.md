# Agentic Engineering Evaluation Framework

[![Engineering gates](https://github.com/natkohn33/agentic-engineering-eval-framework/actions/workflows/ci.yml/badge.svg)](https://github.com/natkohn33/agentic-engineering-eval-framework/actions/workflows/ci.yml)

A reproducible evaluation framework for synthetic device-runtime failure triage. It compares a
rules-based diagnostic baseline with structured LLM reasoning and evidence-validated reasoning.

**AI accelerates engineering execution. Verified evidence determines whether the work advances.**

This is a simulated engineering environment, not a real accelerator implementation or a representation
of Positron's proprietary hardware. No firmware, kernel driver, device control or remediation is implemented.

## Why this exists

A plausible diagnosis is not sufficient to advance an engineering task. This project makes the
boundary inspectable: observations, ranked hypotheses, deterministic evidence checks, evaluator-only
expected outcomes, and machine-readable regression reports. It also exposes the coverage cost of a
conservative gate rather than assuming that more reasoning improves results.

## Architecture and workflow

```mermaid
flowchart TD
  O["Synthetic logs, traces, configuration"] --> B["Rules baseline"]
  O --> L["Structured LLM proposal"]
  L --> C["Challenge alternative explanations"]
  C --> G["Deterministic evidence gate"]
  B --> E["Oracle-based evaluator"]
  L --> E
  G --> E
  T["Separate expected outcomes"] --> E
  E --> R["Reports and CI gates"]
```

The provider receives only observations. The enhanced workflow obtains initial hypotheses, challenges
them in a second call, invokes an approved evidence-validation function and abstains when support is
missing or conflicting. The same validation function is exposed through a local MCP server. The
workflow is fixed orchestration, not an unconstrained autonomous tool-selection loop.

## Browser demo

The Vercel deployment runs the existing deterministic diagnostic engine on allowlisted synthetic
scenarios and displays the recorded comparison. It needs no API key and makes no live AI calls.
See [web deployment](docs/web-demo.md) for the entry point, local launch and security boundary.

## Install and reproduce

Use Python 3.12 and a source checkout. Commands assume the repository root as the working directory.

```bash
git clone https://github.com/natkohn33/agentic-engineering-eval-framework.git
cd agentic-engineering-eval-framework
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.lock
python -m pip install --no-deps .
python -m pytest -q
python -m aeef.cli --trials 3 --output reports/latest.json
python scripts/check_report.py reports/latest.json --previous reports/baseline.json
```

For source edits without reinstalling, set `PYTHONPATH=src` for each command. Do not run tests against
an outdated installed wheel after changing source.

## Measured results

The checked-in [baseline report](reports/baseline.md) contains local measured results; raw per-case
outputs are in [baseline.json](reports/baseline.json). Eighteen evaluation scenarios were run three
times (54 attempts). Timings are local Python wall time, not accelerator performance.

| Approach | Executed benchmark | Exact accuracy | Failure precision | Failure recall | Failure F1 |
|---|---|---:|---:|---:|---:|
| Deterministic | Yes, 54 attempts | 88.89% | 100% | 84.62% | 91.67% |
| LLM-assisted (`gpt-6.1-terra`) | Yes, 54 attempts | 85.19% | 92.31% | 92.31% | 92.31% |
| Evidence-validated LLM | Yes, 54 attempts | 77.78% | 100% | 84.62% | 91.67% |

Baseline: zero false positives, zero unsupported conclusions, 88.89% abstention accuracy, 100%
failure-category coverage, and no execution errors. Coverage means at least one correct case in each
failure category; it does not mean every instance was detected. The two novel prose-only failures
were missed in every trial. Deterministic repeats have zero classification variability.

Mock provider tests verify adapter/orchestration behavior. They are **not LLM benchmark results**.
There is no measured AI accuracy improvement, developer time saving or cost reduction claim.
The [live report and interpretation](reports/live-gpt61terra-run2.md) preserve all three approaches
from the same run. All attempts completed without execution errors. The validation gate eliminated
unsupported outputs under the declared metric but also abstained on healthy cases. Its conservative
policy reduced accuracy. The unvalidated unsupported rate scores every ranked alternative, not just
the top diagnosis; it must not be interpreted as a 100% top-answer fabrication rate.
Development and evaluation fixtures share templates; this public split is a regression corpus, not an
independently authored blind benchmark. See [metric definitions](docs/evaluation-methodology.md).

## Optional live comparison

Explicitly configure `OPENAI_API_KEY` securely in the shell and set `AEEF_MODEL` to your intended model.
Do not paste credentials into files or GitHub issues. Then run:

```bash
python -m aeef.cli --live --trials 3 --output reports/live.json
```

This makes **162 provider requests** for the initial 18-case corpus: one call per LLM case and two per
validated case, across three trials. It evaluates all three approaches on the same split. API errors
are recorded by class and cause a failing exit status. No model is selected by default. Tokens come
from provider usage; estimated USD remains null unless `--input-rate` and `--output-rate` are supplied (USD per million tokens).
The optional manually dispatched GitHub workflow uses a separate `llm-evaluation` environment.
Configure required reviewers and budget controls before enabling credentials there.

## MCP integration

The official MCP Python SDK v1 is constrained and hash-locked. Six read-only tools are implemented:
`read_device_logs`, `parse_runtime_trace`, `inspect_device_configuration`, `lookup_error_signature`,
`validate_diagnostic_evidence`, and `diagnose_fixture`. No arbitrary shell, network probe or unrestricted
filesystem tool is exposed. Only development fixtures beneath the startup working directory are readable.

Run `python -m aeef.mcp_server` from the repository root. A compatible stdio host can launch it with
this configuration (replace the checkout path):

```json
{
  "mcpServers": {
    "synthetic-device-diagnostics": {
      "command": "/absolute/checkout/.venv/bin/python",
      "args": ["-m", "aeef.mcp_server"],
      "cwd": "/absolute/checkout"
    }
  }
}
```

For Codex, use a shell launcher to establish a fixed working directory:

```bash
codex mcp add synthetic-device-diagnostics -- /bin/sh -c 'cd /absolute/checkout && exec .venv/bin/python -m aeef.mcp_server'
```

The shell here is a host startup command with an owner-selected fixed path. It is not a tool exposed
to the agent. Do not substitute untrusted input into it. A real stdio client/server handshake and
calls are tested in `tests/integration/test_mcp.py`.

## Validation and repository map

```bash
ruff check src tests scripts
ruff format --check src tests scripts
mypy src
pytest -q
bandit -r src -q
pip-audit -r requirements.lock --disable-pip
python -m aeef.cli --output reports/ci.json
python scripts/check_report.py reports/ci.json --previous reports/baseline.json
```

Default GitHub Actions performs those checks without paid credentials and retains evaluation artifacts.
Failing checks block the project's release-readiness assessment. Server-side branch protection is a
separate repository setting; do not infer it from the workflow file.

- `src/aeef/`: strict models, engines, provider adapter, validation, evaluation, reporting and MCP server.
- `fixtures/`: versioned synthetic observations and separately typed expected outcomes.
- `skills/`: eleven shared engineering procedures, each with inputs, outputs, tool permissions and failure criteria.
- `tests/`: unit, integration, MCP transport and regression tests.
- `docs/`: architecture, ADRs, threat model, methodology, case study, validation record and portfolio materials.

Read [AGENTS.md](AGENTS.md), [architecture](docs/architecture.md), [ADRs](docs/design-decisions.md),
[security controls](docs/threat-model.md), [limitations](docs/limitations.md), and
[validation record](docs/validation-record.md). Start an interview with the
[five-minute demo](docs/interview-demo.md); résumé and LinkedIn drafts are in
[portfolio copy](docs/portfolio-copy.md).

## Roadmap

Prioritize independently authored private fixtures, richer causal trace/configuration validators,
calibration, cost/budget enforcement, additional provider adapters, and a reviewed hardware-lab trust
boundary. Keep unsupported conclusions and false positives visible while measuring any added AI value.

AI assistance contributed implementation and documentation. Automated evidence is recorded; an agent's
own assertion is not independent human approval. MIT licensed.
