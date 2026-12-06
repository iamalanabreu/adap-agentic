# adap/

ADAP core, with no Agno dependency: the type index, the output guard and the only write.

- **In:** `schemas.py` (types the agent can propose: official ASO CRDs pinned by sha256 and the golden path RGDs), `guard.py` (the guard: allowed group, schema with no unknown field, CEL policies from `platform/policies/`, path), `gitops.py` (checks and opens a draft PR in the GitOps repo, or simulates without credentials) and `tools.py` (instructions and the agent's five tools).
- **Out:** knowledge about one specific resource (goes in a plugin), AgentOS wiring (`app/`), secrets.
- **Why:** [ADR-0001](../docs/adr/0001-free-inside-locked-at-output.md) and [ADR-0002](../docs/adr/0002-policy-lock-at-output.md). Tests in `tests/test_guard.py`, `tests/test_gitops.py` and `tests/test_agent_tools.py`.
