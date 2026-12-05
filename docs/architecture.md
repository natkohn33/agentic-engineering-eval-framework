# Architecture

This repository simulates device-runtime diagnostics. It neither implements an accelerator nor
models Positron hardware. Python package `aeef` groups components by modules rather than multiple
top-level packages to keep imports, packaging, and ownership explicit.

```mermaid
flowchart TD
  F["Synthetic observations"] --> B["Deterministic baseline"]
  F --> A["Provider adapter"]
  A --> P["Initial hypotheses"]
  P --> C["Adversarial second pass"]
  C --> V["Evidence policy gate"]
  F --> V
  B --> E["Evaluator"]
  A --> E
  V --> E
  O["Evaluator-only oracle"] --> E
  E --> R["Measured report and release gates"]
```

The evaluator loads `Fixture`, passes only `Observation` into engines, and scores results against
`Truth`. This API boundary prevents accidental oracle transmission to a provider. It is not a sandbox
against a malicious engine running with filesystem access. Development fixtures alone are accessible
through the MCP server. The CLI can score evaluation fixtures; MCP clients cannot request their paths.

The deterministic engine recognizes active simulator signatures, ignores historical events, requires
error severity for failures, and abstains on conflicts. The LLM engine uses a typed provider protocol.
The validated engine obtains a fresh challenge response and then calls the same pure validation
function exposed through MCP. It does not require a running MCP transport for in-process evaluation.
MCP JSON-RPC transport is tested separately. This avoids mixing transport overhead into classification
while allowing coding agents to use the same tools.

The gate checks evidence IDs, category support, competing active categories, abstention coherence,
and unsupported verification claims. It cannot prove semantic truth of arbitrary log prose. Sharing
the signature policy with the baseline is intentional but creates correlated blind spots.

No tool executes generated shell commands, remediation, firmware writes, network probes, or paid API
calls. The validated workflow's approved tool is the evidence validator; suggested next steps remain
recommendations requiring a human-controlled experiment.
