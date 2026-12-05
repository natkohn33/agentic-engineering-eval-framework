# Five-minute technical interview walkthrough

0:00–0:40 — Frame the problem. “This is a synthetic diagnostic environment. I wanted an inspectable
way to decide when agent output is supported enough to advance an engineering task.” Open architecture.

0:40–1:30 — Show `boot.json`, `conflicting.json`, and the separate expected outcome. Explain why an
engine receives Observation only. Run `python -m aeef.cli --output reports/demo.json`.

1:30–2:20 — Read the measured report. The baseline recognizes explicit signatures but misses the two
novel prose-only failures. Explain binary failure F1 versus exact-category accuracy. Do not claim a
real accelerator benchmark or statistically independent held-out result.

2:20–3:10 — Open `validation.py`. Show that a real evidence ID with the wrong category is still
rejected. Run `pytest tests/unit/test_safety.py -q`. Confidence cannot override deterministic checks.

3:10–4:00 — Run `pytest tests/integration/test_mcp.py -q`. Explain the actual stdio round-trip, fixed
fixture root, path restrictions, and why there is no arbitrary shell tool.

4:00–4:40 — Open CI and the optional live workflow. Explain that all default gates require no API key.
Live evaluation compares all three approaches, records usage, and can expose worse agent performance.
No live result is claimed before execution.

4:40–5:00 — State the next experiment: externally authored private cases and richer trace checks.
Connect this to your platform engineering workflow: agents accelerate implementation; independent
evidence and human judgment determine advancement.
