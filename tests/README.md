# tests/

Deterministic tests, with no model key and no network: output guard, GitOps PR, agent tools and base gates. They run in CI on every PR.

- **In:** `pytest` tests for scripts and base logic (e.g. the identity gate).
- **Out:** model evaluations (`evals/`).
