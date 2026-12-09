# Project Map - adap-agentic

Status: written by an AI session from the repository (2026-12-09).

## Project purpose
ADAP, an agentic IDP on Agno: teams ask by chat or ticket, the agent reasons with read-only tools and its only write is a draft GitOps PR that a human approves before Argo CD applies it.

## Stack
- Python 3.14 (uv), Agno 3.1.12 / AgentOS (FastAPI, port 8000), PostgreSQL via Docker Compose
- Target platform: GitHub, Azure Service Operator (ASO v2.23.0 CRDs, pinned), kro, Argo CD
- Detected from: pyproject.toml, requirements.txt, Dockerfile, .github/workflows

## Structure
- `adap/` — domain layer, no Agno: `schemas.py` (type index from ASO CRDs), `guard.py` (schema, unknown fields, CEL policies, path), `gitops.py` (draft PR, simulated without credentials), `docs.py` (official docs reader), `contracts.py`, `tools.py` (the agent's tools as plain functions)
- `agents/adap/` — composition: `create_adap()` factory and `instructions.md` (the prompt)
- `app/` — runtime: `main.py` (AgentOS), `registry.py`, `settings.py` (models, shared learning)
- `contracts/` — JSON Schemas for the proposal and house standard notes
- `platform/` — `crds.lock.json` and CEL policies in `policies/`
- `plugins/` — optional golden paths (SKILL.md + kro RGD)
- `knowledge/standards/` — house standard notes, written only after a reviewed PR
- `docs/adr/` — decisions; `docs/debt.md` — what is decided but not validated
- `evals/` — real-model scenarios (`adap_real.py`); `tests/` — deterministic tests, no model key

## Relationships
- `app/main.py` and `evals/adap_real.py` build the agent with `agents/adap.create_adap()`; tests do too, with SQLite or in-memory databases and a fake model server.
- `adap/tools.py` is the only bridge between the agent and the domain layer.

## Suggested first reads
- `AGENTS.md`, `docs/adr/0005-agent-structure.md`, `docs/debt.md`
