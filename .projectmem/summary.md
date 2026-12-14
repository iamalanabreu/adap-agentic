# projectmem - adap-agentic

_Last updated: 2026-12-14_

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
- ...6 earlier decisions not shown (`pjm search`, or `search_events(query)` via MCP)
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
- ADR-0011 accepted by the owner (2026-12-13), merged in PR #20: one agent delivers every part, short core plus a guide per capability read with read_guide; map says adap/not-yet/never. Next: cycle 2, repository and pipeline. [docs/adr/0011-one-agent-delivers-every-part.md]
- ADR-0012 (proposed): a repository is ADAP's own kind adap.io/v1alpha1 RepositoryRequest in the same draft PR (requests/repositories/<team>/), template chosen with read-only read_template, created private after the merge by platform/repositories workflow with a GitHub App. [platform/repositories/]
- Repository automation: an existing repo is ADAP's only with topics adap+team-<ns> AND template_repository == <org>/<prefix><template>; else collision, no write. Install uses --require-hashes. A before commit missing from the clone re-reads every request. [platform/repositories/create.py]
- Cycle 3 (ADR-0013, proposed): workload = kro Workload golden path; kro runs in each environment cluster, guard writes workloads/<env>/<team>/<name>.yaml, hub ApplicationSet per env; k8s namespace = team; workload Azure identity is debt; baseline enforced by RGD and by-characteristic cluster rules. [plugins/workload/]

## Notes
- New feature: feat(plugins): the workload golden path, a kro Workload with a fixed security baseline [adap/schemas.py]
- New feature: feat(guard): a workload goes to workloads/<environment>/<team>/, for its own team and environment [adap/gitops.py]
- New feature: feat(inventory): the catalog lists a team's workloads per environment [adap/inventory.py]
- New feature: feat(platform): install files for workloads and ADR-0013 (proposed) [tests/test_workloads_install.py]
- gotcha: kro v0.10.0 cannot resolve ${schema.spec.x} when the instance omits an optional field with no default (instance stays IN_PROGRESS, 'no such key'). Give every optional RGD field a default, e.g. map[string]string | default={}. [plugins/workload/assets/platform/rgd.yaml]
- New feature: feat(ecosystem): services and workers are delivered as a kro Workload [tests/test_ecosystem.py]
- New feature: feat(plugins): a new service's workload is a Workload in the same pull request [tests/test_guides.py]
- New feature: feat(inventory): a workload comes with its current spec [adap/inventory.py]
- gotcha: kro v0.10.0 refuses to update an installed RGD's CRD when a field gains minimum/maximum ("breaking changes detected") and keeps the CRD when the RGD is deleted; tightening a golden path field later needs a planned migration (delete instances, RGD and CRD). [plugins/workload/assets/platform/rgd.yaml]
- gotcha: the eval model gateway keeps memory across requests: identical scenario names repeated in one session made the model claim an earlier draft PR existed and invent a PR URL. Vary names (uuid) when repeating a scenario to measure ADAP alone. [evals/adap_real.py]

## Key files
- `adap/tools.py`
- `agents/adap/instructions.md`
- `plugins/.blueprints/new-service.json`
- `adap/inventory.py`
- `evals/adap_real.py`
- `tests/test_agent.py`
- `adap/gitops.py`
- `tests/test_guard.py`
- `plugins/new-service/SKILL.md`
- `AGENTS.md`
- `tests/test_guides.py`
- `adap/README.md`
- `README.md`
- `tests/test_gitops.py`
- `tests/test_inventory.py`
- `knowledge/ecosystem/application.yaml`
- `adap/schemas.py`
- `platform/repositories/create.py`
- `platform/repositories/README.md`
- `contracts/proposal.schema.json`

## Open questions
- None logged yet.
