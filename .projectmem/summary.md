# projectmem - adap-agentic

_Last updated: 2026-12-15_

## Project purpose
ADAP, an agentic IDP on Agno: teams ask by chat or ticket, the agent reasons with read-only tools and its only write is a draft GitOps PR that a human approves before Argo CD applies it.

## Recent issues
- [OPEN] #0009 Full eval 13/14 on the repository branch: the Redis request read the new-service guide once (must_not_call read_guide) [plugins/new-service/SKILL.md] (open)
  - Partial attempt: Repeated redis-without-golden-path 4x on the branch and 4x on main's text: main read the guide 1/4 (same failure), branch 3/4 with the other run failing on a 4th write attempt after source refusals — model variation, not this branch; left open as baseline, noted in debt D01
- [OPEN] #0006 After read_guide, 3 of 16 first answers to English requests came in Portuguese (main: about 1 in 30); guide scaffolding is Portuguese [adap/tools.py] (open)
  - Partial attempt: Added "keep answering in the requester's language" to the read_guide description: guide scenarios 2 of 16 first answers in Portuguese (3 of 16 before). Scenarios that read no guide: 2 of 8. The drift is not the guide's; it is baseline variation of this model. [adap/tools.py]
- [DONE] #0010 Workload evals 3/4 each: "run <app> from <image>" read as a new service (RepositoryRequest added); new-version needed a 4th write for choice sources [plugins/new-service/SKILL.md] (fixed)
- [DONE] #0008 Guide said list_instances by team shows what is shared; a team filter hides other teams' shared instances, so the agent asked for the gateway id (1 of 10 runs) [plugins/.blueprints/new-service.json] (fixed)
- [DONE] #0007 A private storage request (account + private endpoint) read the new-service guide in its second turn; answer not affected [plugins/.blueprints/new-service.json] (fixed)
- [DONE] #0005 Eval id made of zeros came back from the model as [CARD_REDACTED]; guard accepted the corrupted armId (ASO pattern allows any text) [evals/adap_real.py] (fixed)
- [DONE] #0004 Prompt line "ask once for its Azure resource id" made the agent hold back a Redis proposal to ask for subnet and DNS ids [agents/adap/instructions.md] (fixed)
- [DONE] #0003 list_instances' team filter never reached the model: Agno reserves the tool parameter name `team` and hides it [adap/tools.py] (fixed)
- [DONE] #0002 Real-model evals (gateway model): redis-without-golden-path and private-storage-without-standard do not open the PR after confirmation; model also called nonexistent memory_search [evals/adap_real.py] (fixed)
- [DONE] #0001 E2E: duplicate not detected; model called list_instances(kind='StorageAccount') but golden path kind is StorageAccountRequest, exact filter missed PR #2 [adap/inventory.py] (fixed)

## Decisions
- ...9 earlier decisions not shown (`pjm search`, or `search_events(query)` via MCP)
- Cluster bindings are generated, not hand-written: python -m adap.bindings emits one Deny ValidatingAdmissionPolicyBinding per policy, scoped with guard._matches (characteristic policies only on type versions with the field). Proven on kube-apiserver v1.37.4. [adap/bindings.py]
- ADR-0007 (proposed): the requester's teams come from a claim of the token AgentOS verified (run authorization context, ADAP_TEAMS_CLAIM, default `teams`); open_gitops_pr and list_instances only serve those teams; create_adap fails closed without an identity unless authorization=False. [agents/adap/__init__.py]
- ADR-0008 (proposed): the platform ecosystem is knowledge, not templates: knowledge/ecosystem/ maps components by domain (types, name pattern, needs, delivery adap|outside), read by list_components and citable as source `platform ecosystem`; organization-specific components live in a private... [knowledge/ecosystem/]
- Owner accepted ADR-0006 (GitOps repo is the catalog), ADR-0007 (teams from the verified identity) and ADR-0008 (platform ecosystem as knowledge) on 2026-12-12 and asked for PRs #15, #16 and #17 to be merged into main. [docs/adr/]
- ADR-0009 (proposed): a new service is delivered whole; repository and pipeline are on GitHub, by a request in the GitOps repo applied by a platform automation. Knowledge only for now (ecosystem map and prompt): no template schema, request type, tool or automation until real requests shape them. [docs/adr/0009-a-service-is-delivered-whole.md]
- Owner accepted ADR-0009 (a new service is delivered whole, repository and pipeline included; knowledge only for now) on 2026-12-12 and asked for PR #18 to be merged into main. [docs/adr/0009-a-service-is-delivered-whole.md]
- ADR-0010 (proposed): a resource is shared when its team is in ADAP_SHARED_TEAMS and its manifest carries adap.io/azure-id; every requester may list it with that id through list_instances. Reading only: the write stays limited to the requester's teams. [adap/inventory.py]
- Owner accepted ADR-0010 (what a platform team shares is readable by every requester, with its Azure id) on 2026-12-12 and asked for PR #19 to be merged into main. [docs/adr/0010-what-the-platform-shares-is-readable.md]
- ADR-0011 accepted by the owner (2026-12-13), merged in PR #20: one agent delivers every part, short core plus a guide per capability read with read_guide; map says adap/not-yet/never. Next: cycle 2, repository and pipeline. [docs/adr/0011-one-agent-delivers-every-part.md]
- ADR-0012 (proposed): a repository is ADAP's own kind adap.io/v1alpha1 RepositoryRequest in the same draft PR (requests/repositories/<team>/), template chosen with read-only read_template, created private after the merge by platform/repositories workflow with a GitHub App. [platform/repositories/]
- Repository automation: an existing repo is ADAP's only with topics adap+team-<ns> AND template_repository == <org>/<prefix><template>; else collision, no write. Install uses --require-hashes. A before commit missing from the clone re-reads every request. [platform/repositories/create.py]
- Cycle 3 (ADR-0013, proposed): workload = kro Workload golden path; kro runs in each environment cluster, guard writes workloads/<env>/<team>/<name>.yaml, hub ApplicationSet per env; k8s namespace = team; workload Azure identity is debt; baseline enforced by RGD and by-characteristic cluster rules. [plugins/workload/]
- Follow-up of a request (ADR-0014, proposed): one read-only tool request_status; stage computed in code from three layers (GitHub proposal, hub Argo CD delivery, live object's status read through Argo CD); no cluster credential; team checked before any HTTP call; never returns a spec. [adap/status.py]
- request_status: a request whose merge is in the compared revision and whose own resource is Synced goes on to readiness even if the Application's sync failed or retries; sync-failed is only for a request not delivered. Every cluster text is bounded (10 conditions, 10 lists, 63 chars but message). [adap/status.py]
- Workload golden path: each Deployment is ready only with observedGeneration == metadata.generation, updatedReplicas == spec.replicas and availableReplicas == spec.replicas, so a new version is not ready while old pods serve. Proven on kro v0.10.0 locally (no kubelet); change via the blueprint. [plugins/.blueprints/workload.json]

## Notes
- New feature: feat(status): what Argo CD did with a merged request [adap/inventory.py]
- New feature: feat(status): whether the resource is ready, and why not [adap/status.py]
- New feature: feat(plugins): a golden path is active when what it creates is ready [tests/test_guard.py]
- New feature: feat(agent): request_status, the eleventh tool, read-only [adap/tools.py]
- New feature: feat(plugins): the follow-up guide [tests/test_guides.py]
- gotcha: Argo CD AppProject `!` destination rules do not cover cluster-scoped objects. With Namespace in clusterResourceWhitelist (needed by CreateNamespace=true), a hand-merged Namespace can relabel kube-system; deny system namespaces by name in clusterResourceBlacklist (v3.6.6, local proof). [platform/workloads/applicationset.yaml]
- gotcha: with automated sync, Argo CD v3.6.6 retries a refused sync: operationState.phase stays Running with retryCount>0 for minutes, then Failed after 5 retries with a SyncError condition. A status reader must treat Running+retryCount>0 as a failed sync. [adap/status.py]
- New feature: feat(local): a kind cluster for local tests and a quick start in three levels [scripts/local-cluster.sh]
- gotcha: once bound, adap-workload-baseline denies UPDATES of any Deployment that does not meet it, kro's and Argo CD's own included (re-apply of kro v0.10.0 manifest unchanged was denied). Install policies last; upgrade kro with bindings on Warn (D21). [platform/policies/workload-baseline.yaml]
- gotcha: PyYAML safe_load reads ASO CRD field names like `on` as booleans (YAML 1.1) and corrupts the CRD on re-dump; scripts/local-cluster.sh uses a loader where only true/false are booleans and emits JSON. [scripts/local-cluster.sh]

## Key files
- `adap/tools.py`
- `agents/adap/instructions.md`
- `adap/inventory.py`
- `evals/adap_real.py`
- `plugins/.blueprints/new-service.json`
- `adap/status.py`
- `tests/test_agent.py`
- `tests/test_guard.py`
- `adap/gitops.py`
- `tests/test_status.py`
- `AGENTS.md`
- `plugins/new-service/SKILL.md`
- `tests/test_guides.py`
- `plugins/.blueprints/workload.json`
- `adap/README.md`
- `docs/e2e.md`
- `docs/debt.md`
- `adap/schemas.py`
- `platform/repositories/README.md`
- `platform/repositories/create.py`

## Open questions
- None logged yet.
