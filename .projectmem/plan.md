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

- [ ] Repo housekeeping: `main` as default branch (owner), close PR #12, recreate dependabot PR #13 against `main`, delete merged `claude/project-thread-*` branches
- [x] (2026-12-11, PR #15, docs/e2e.md) Prove what exists end to end; left for the owner: Argo CD and ASO in a real cluster, the AgentOS UI, `make up`. Was: `make up` + approve/reject `open_gitops_pr` in the UI (D06/D14), `make evals` with network (D01/D13), test GitOps repo + Argo CD (D05), decide on the double confirmation of ADR-0005

## Next
_Queued, but not started._

Direction: ADAP replaces a Backstage-style IDP for resource delivery. It already beats the scaffolder (any ASO kind, no forms, policy at the output); the gaps are everything after the request.

- [ ] (in review, PR claude/adr-0006-inventory) ADR-0006 catalog: the GitOps repo (`instances/<team>/`) is the catalog; ownership labels (`adap.io/team`, `adap.io/requested-by`, `adap.io/pr`) enforced by a CEL policy; read-only tool `list_instances(team, kind?)`. Scope change via project-context-architect first
- [ ] ADR-0007 identity and authorization per team (D08): JWT `sub`/groups -> team; `propose` refuses another team's namespace; CODEOWNERS per `instances/<team>/` in the GitOps repo
- [ ] Status feedback: read-only `get_status(pr | instance)` (PR state, Argo CD sync/health, ASO `Ready`)
- [ ] Day-2: update and delete through the same draft PR path; delete needs an explicit policy; new `proposal.schema.json` version (ADR-0004)
- [ ] Ticket channel: GitHub issue (label `adap`) -> agent run -> reply and PR link on the issue

## Someday / maybe

- Repo/app/pipeline scaffolding (D04, needs a declarative GitHub controller)
- Compliance scorecards: policies run against the catalog
- Private variants of the golden paths (D12)

## Shipped
_Move completed plans here so the top stays about the future._
