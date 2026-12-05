# Contributing

Use Python 3.12. Create a branch and install `requirements.lock` plus this project with `--no-deps`.
Run the commands in README before opening a PR. Explain trigger, expected behavior, counterexamples,
and test evidence. Changes to fixtures, scoring definitions, dependency locks, or thresholds require
explicit rationale. Do not call a public regression split a blind benchmark.

Skill definitions in `skills/` are shared repository assets, not automatically installed personal
skills. Use them explicitly in a coding agent and keep tool permissions constrained by AGENTS.md.
