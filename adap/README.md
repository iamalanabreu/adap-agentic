# adap/

ADAP core, with no Agno dependency: the type index, the output guard and the only write.

- **In:** `schemas.py` (types the agent can propose: official ASO CRDs pinned by sha256 and the golden path RGDs), `guard.py` (the guard: allowed group, schema with no unknown field, CEL policies from `platform/policies/`, path), `contracts.py` (checks against `contracts/` and reads house standards from `knowledge/standards/`), `docs.py` (official docs on demand: fixed site list, cache with date and sha256), `gitops.py` (checks, states each choice's source, labels `adap/no-standard` and opens a draft PR in the GitOps repo, or simulates without credentials) and `tools.py` (the agent's six tools as plain functions that return JSON).
- **Out:** knowledge about one specific resource (goes in a plugin), the agent's composition and prompt (`agents/adap/`), AgentOS wiring (`app/`), secrets.
- **Why:** [ADR-0001](../docs/adr/0001-free-inside-locked-at-output.md) and [ADR-0002](../docs/adr/0002-policy-lock-at-output.md) and [ADR-0003](../docs/adr/0003-knowledge-base-with-citations.md). Tests in `tests/test_guard.py`, `tests/test_gitops.py`, `tests/test_docs.py` and `tests/test_agent_tools.py`.
