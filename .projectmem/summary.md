# projectmem - adap-agentic

_Last updated: 2026-12-11_

## Project purpose
ADAP, an agentic IDP on Agno: teams ask by chat or ticket, the agent reasons with read-only tools and its only write is a draft GitOps PR that a human approves before Argo CD applies it.

## Recent issues
- [DONE] #0002 Real-model evals (gateway model): redis-without-golden-path and private-storage-without-standard do not open the PR after confirmation; model also called nonexistent memory_search [evals/adap_real.py] (fixed)
- [DONE] #0001 E2E: duplicate not detected; model called list_instances(kind='StorageAccount') but golden path kind is StorageAccountRequest, exact filter missed PR #2 [adap/inventory.py] (fixed)

## Decisions
- ADR-0001: free inside (read-only tools), locked at the output: the only write is open_gitops_pr, a draft PR; a human approves and Argo CD applies [docs/adr/0001-free-inside-locked-at-output.md]
- ADR-0002: no plugin per resource; any ASO CRD is allowed if it passes the pinned official schema, has no unknown field and passes the CEL policies in platform/policies [docs/adr/0002-policy-lock-at-output.md]
- ADR-0003: policies by characteristic (adap.io/when-schema-has); read_docs on fixed official domains; every PR choice cites its source; house notes only after a reviewed PR [docs/adr/0003-knowledge-base-with-citations.md]
- ADR-0004: versioned contracts in contracts/ (proposal.schema.json, standard.schema.json); open_gitops_pr takes the request as data [docs/adr/0004-versioned-contracts.md]
- ADR-0005: one factory create_adap(); prompt in instructions.md; ADAP_MODEL env; open_gitops_pr pauses for human approval (requires_confirmation_tools); tool_call_limit 40; no skills= (LocalSkills can run scripts) [docs/adr/0005-agent-structure.md]
- English everywhere in the repo (code, tool names, docs, commits); the agent answers each requester in their language [AGENTS.md]
- Agent memory under contract: besides the 6 ADAP tools the model only gets update_profile and update_user_memory (the requester's own memory); memory is a hint, never authorization; no secrets. Pinned by tests/test_agent.py [agents/adap/instructions.md]
- ADR-0006 (proposed): the GitOps repo is the catalog. Delivered = instances/<team>/<group>/<kind>-<name>.yaml on GITOPS_BASE; pending = open adap/proposal-* PRs. Read-only tool list_instances (adap/inventory.py, GET only); agent checks it before proposing. No ownership labels until ADR-0007... [docs/adr/0006-gitops-repo-is-the-catalog.md]

## Notes
- InMemoryDb does not store learnings (raises NotImplementedError, swallowed by the store): test memory with SqliteDb
- events.jsonl must stay versioned: summary.md is rebuilt from it
- Merge: Merge pull request #14 from iamalanabreu/claude/project-thread-hhtj3w
- New feature: feat: the GitOps repository is the catalog (ADR-0006, proposed) [adap/inventory.py]
- New feature: feat: optional git transport for the GitOps write [adap/gitops.py]

## Key files
- `adap/inventory.py`
- `evals/adap_real.py`
- `agents/adap/instructions.md`
- `docs/adr/0005-agent-structure.md`
- `AGENTS.md`
- `docs/adr/0006-gitops-repo-is-the-catalog.md`
- `adap/tools.py`
- `adap/gitops.py`
- `tests/test_gitops.py`
- `docs/adr/0001-free-inside-locked-at-output.md`
- `docs/adr/0002-policy-lock-at-output.md`
- `docs/adr/0003-knowledge-base-with-citations.md`
- `standard.schema.json`
- `docs/adr/0004-versioned-contracts.md`
- `proposal.schema.json`
- `instructions.md`
- `tests/test_agent.py`
- `summary.md`
- `docs/context/adap/CONTEXT.md`
- `docs/context/adap/context.json`

## Open questions
- None logged yet.
