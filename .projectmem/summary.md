# projectmem - adap-agentic

_Last updated: 2026-12-12_

## Project purpose
ADAP, an agentic IDP on Agno: teams ask by chat or ticket, the agent reasons with read-only tools and its only write is a draft GitOps PR that a human approves before Argo CD applies it.

## Recent issues
- [DONE] #0005 Eval id made of zeros came back from the model as [CARD_REDACTED]; guard accepted the corrupted armId (ASO pattern allows any text) [evals/adap_real.py] (fixed)
- [DONE] #0004 Prompt line "ask once for its Azure resource id" made the agent hold back a Redis proposal to ask for subnet and DNS ids [agents/adap/instructions.md] (fixed)
- [DONE] #0003 list_instances' team filter never reached the model: Agno reserves the tool parameter name `team` and hides it [adap/tools.py] (fixed)
- [DONE] #0002 Real-model evals (gateway model): redis-without-golden-path and private-storage-without-standard do not open the PR after confirmation; model also called nonexistent memory_search [evals/adap_real.py] (fixed)
- [DONE] #0001 E2E: duplicate not detected; model called list_instances(kind='StorageAccount') but golden path kind is StorageAccountRequest, exact filter missed PR #2 [adap/inventory.py] (fixed)

## Decisions
- ...2 earlier decisions not shown (`pjm search`, or `search_events(query)` via MCP)
- ADR-0003: policies by characteristic (adap.io/when-schema-has); read_docs on fixed official domains; every PR choice cites its source; house notes only after a reviewed PR [docs/adr/0003-knowledge-base-with-citations.md]
- ADR-0004: versioned contracts in contracts/ (proposal.schema.json, standard.schema.json); open_gitops_pr takes the request as data [docs/adr/0004-versioned-contracts.md]
- ADR-0005: one factory create_adap(); prompt in instructions.md; ADAP_MODEL env; open_gitops_pr pauses for human approval (requires_confirmation_tools); tool_call_limit 40; no skills= (LocalSkills can run scripts) [docs/adr/0005-agent-structure.md]
- English everywhere in the repo (code, tool names, docs, commits); the agent answers each requester in their language [AGENTS.md]
- Agent memory under contract: besides the 6 ADAP tools the model only gets update_profile and update_user_memory (the requester's own memory); memory is a hint, never authorization; no secrets. Pinned by tests/test_agent.py [agents/adap/instructions.md]
- ADR-0006 (proposed): the GitOps repo is the catalog. Delivered = instances/<team>/<group>/<kind>-<name>.yaml on GITOPS_BASE; pending = open adap/proposal-* PRs. Read-only tool list_instances (adap/inventory.py, GET only); agent checks it before proposing. No ownership labels until ADR-0007... [docs/adr/0006-gitops-repo-is-the-catalog.md]
- GitOps write has two transports: api (default, GITHUB git data API) and git (GITOPS_TRANSPORT=git, git push with machine credentials, PR still opened over the API as draft). Guard and contract run before either. [adap/gitops.py]
- Cluster bindings are generated, not hand-written: python -m adap.bindings emits one Deny ValidatingAdmissionPolicyBinding per policy, scoped with guard._matches (characteristic policies only on type versions with the field). Proven on kube-apiserver v1.37.4. [adap/bindings.py]
- ADR-0007 (proposed): the requester's teams come from a claim of the token AgentOS verified (run authorization context, ADAP_TEAMS_CLAIM, default `teams`); open_gitops_pr and list_instances only serve those teams; create_adap fails closed without an identity unless authorization=False. [agents/adap/__init__.py]
- ADR-0008 (proposed): the platform ecosystem is knowledge, not templates: knowledge/ecosystem/ maps components by domain (types, name pattern, needs, delivery adap|outside), read by list_components and citable as source `platform ecosystem`; organization-specific components live in a private... [knowledge/ecosystem/]
- Owner accepted ADR-0006 (GitOps repo is the catalog), ADR-0007 (teams from the verified identity) and ADR-0008 (platform ecosystem as knowledge) on 2026-12-12 and asked for PRs #15, #16 and #17 to be merged into main. [docs/adr/]
- ADR-0009 (proposed): a new service is delivered whole; repository and pipeline are on GitHub, by a request in the GitOps repo applied by a platform automation. Knowledge only for now (ecosystem map and prompt): no template schema, request type, tool or automation until real requests shape them. [docs/adr/0009-a-service-is-delivered-whole.md]
- Owner accepted ADR-0009 (a new service is delivered whole, repository and pipeline included; knowledge only for now) on 2026-12-12 and asked for PR #18 to be merged into main. [docs/adr/0009-a-service-is-delivered-whole.md]
- ADR-0010 (proposed): a resource is shared when its team is in ADAP_SHARED_TEAMS and its manifest carries adap.io/azure-id; every requester may list it with that id through list_instances. Reading only: the write stays limited to the requester's teams. [adap/inventory.py]
- Owner accepted ADR-0010 (what a platform team shares is readable by every requester, with its Azure id) on 2026-12-12 and asked for PR #19 to be merged into main. [docs/adr/0010-what-the-platform-shares-is-readable.md]

## Notes
- New feature: feat: the GitOps repository is the catalog (ADR-0006, proposed) [adap/inventory.py]
- New feature: feat: optional git transport for the GitOps write [adap/gitops.py]
- New feature: feat: cluster bindings for the policies and an end-to-end runbook [adap/bindings.py]
- Cloud sandbox: dockerd starts (run it), but kind/k3s cannot run pods (runc refused oom_score_adj); use kube-apiserver + etcd container + kro as a local process (docs/e2e.md). GitHub API file writes are refused by the proxy: use GITOPS_TRANSPORT=git. [docs/e2e.md]
- New feature: feat: the requester's teams come from the verified identity (ADR-0007, proposed) [adap/authz.py]
- New feature: feat: the platform ecosystem as knowledge the agent starts with (ADR-0008, proposed) [adap/ecosystem.py]
- Merge: Merge pull request #17 from iamalanabreu/claude/adr-0008-ecosystem
- New feature: feat: the agent treats a new service as one delivery, repository and pipeline included (ADR-0009, proposed) [evals/adap_real.py]
- Merge: Merge pull request #18 from iamalanabreu/claude/adr-0009-service-delivery
- New feature: feat: what a platform team shares is readable by every requester, with its Azure id (ADR-0010, proposed) [adap/inventory.py]

## Key files
- `agents/adap/instructions.md`
- `adap/inventory.py`
- `adap/tools.py`
- `evals/adap_real.py`
- `AGENTS.md`
- `adap/gitops.py`
- `README.md`
- `adap/README.md`
- `tests/test_agent.py`
- `docs/context/adap/CONTEXT.md`
- `docs/context/adap/context.json`
- `tests/test_gitops.py`
- `contracts/proposal.schema.json`
- `graphify-out/graph.json`
- `graphify-out/GRAPH_REPORT.md`
- `docs/e2e.md`
- `docs/adr/0009-a-service-is-delivered-whole.md`
- `docs/adr/0005-agent-structure.md`
- `docs/adr/0006-gitops-repo-is-the-catalog.md`
- `tests/test_inventory.py`

## Open questions
- None logged yet.
