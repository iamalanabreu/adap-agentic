# adap-agentic — plan

> Editable **intent** file: ideas + plans — what we *mean to do*.
> This is NOT the event log. `events.jsonl` -> `summary.md` records what
> *happened*; this file records what we *intend*. The AI reads it at
> session start and edits it directly (like `PROJECT_MAP.md`): add ideas
> and plans, check items off, move done work down to Shipped. Plans are
> never logged as events.

## Ideas
_Loose thoughts, not yet committed to._

## Active plans
_What we're working toward now. Use `- [ ]` / `- [x]` checklists._

- [ ] ADR-0011 (proposed, branch `claude/adr-0011-one-agent-capability-guides`): one agent delivers every part; short core plus a guide per capability (`read_guide`, first guide `new-service`); the map says `adap`, `not-yet` or `never` instead of who else delivers; approval is GitHub's. Design in docs/superpowers/specs/, plan in docs/superpowers/plans/. Left: owner accepts and merges
- [ ] Repo housekeeping: `main` as default branch (owner), close PR #12, recreate dependabot PR #13 against `main`, delete merged `claude/project-thread-*` branches
- [x] (2026-12-11, PR #15, docs/e2e.md) Prove what exists end to end; left for the owner: Argo CD and ASO in a real cluster, the AgentOS UI, `make up`. Was: `make up` + approve/reject `open_gitops_pr` in the UI (D06/D14), `make evals` with network (D01/D13), test GitOps repo + Argo CD (D05), decide on the double confirmation of ADR-0005

## Next
_Queued, but not started._

Direction (owner, 2026-12-12): ADAP is the whole IDP as one agent. There is no platform team and no service team to hand part of a delivery to: every function of a Backstage-style IDP becomes a capability of the agent, a guide each, all through the one draft GitOps PR. The order below is the owner's.

- [ ] Cycle 2, repository and pipeline (D04): a guide; the request in the GitOps repository; the automation that turns it into a GitHub repository after the merge, delivered by ADAP itself; the organization's standard as an example repository the agent reads, not a schema
- [ ] Cycle 3, the application in the cluster: a kro golden path for the workload (Deployment, Service, Ingress), in the same PR and under the same guard
- [ ] Cycle 4, follow-up: read-only status of a request (PR state, Argo CD sync/health, ASO `Ready`)
- [ ] Day-2: update and delete through the same draft PR path; delete needs an explicit policy; new `proposal.schema.json` version (ADR-0004)
- [ ] Ticket channel: GitHub issue (label `adap`) -> agent run -> reply and PR link on the issue

## Someday / maybe

- A second helper agent, if one agent with guides stops being enough (owner: not now, no split by specialty)
- Compliance scorecards: policies run against the catalog
- Private variants of the golden paths (D12)

## Shipped
_Move completed plans here so the top stays about the future._

- [x] (2026-12-12, accepted and merged) ADR-0006 catalog: the GitOps repo (`instances/<team>/`) is the catalog; ownership labels (`adap.io/team`, `adap.io/requested-by`, `adap.io/pr`) enforced by a CEL policy; read-only tool `list_instances(team, kind?)`. Scope change via project-context-architect first
- [x] (2026-12-12, accepted and merged) ADR-0007 identity and authorization per team (D08): teams from a claim of the verified token; the write and the inventory refuse another team; who asked recorded in the PR and in an annotation; CODEOWNERS per `instances/<team>/` documented in docs/e2e.md. Left: real identity provider, admin role for the platform team
- [x] (2026-12-12, accepted and merged) ADR-0008 platform ecosystem as knowledge: `knowledge/ecosystem/` (70 components, 44 delivered by ADAP), contract, `list_components`, source `platform ecosystem`, private overlay by `ADAP_ECOSYSTEM_EXTRA`. Left: naming policy, a kro golden path for application workloads, house standards per component
- [x] (2026-12-12, accepted and merged) ADR-0009 a new service is delivered whole: repository and pipeline are part of the delivery, on GitHub, by a request in the GitOps repository plus a platform automation; knowledge only for now (ecosystem map and prompt), no new tool or schema
- [x] (2026-12-12, accepted and merged) ADR-0010 what a platform team shares is readable by every requester: teams in `ADAP_SHARED_TEAMS`, manifests annotated `adap.io/azure-id`; `list_instances` gives the id; the write is unchanged
