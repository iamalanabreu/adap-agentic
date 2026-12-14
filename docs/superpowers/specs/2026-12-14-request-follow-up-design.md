# Follow-up of a request: ADAP says where a request is and why it is not ready

- **Status:** approved by the owner (2026-12-14), with the recommended option of each of the
  four decisions in section 1. Plan:
  [2026-12-14-request-follow-up.md](../plans/2026-12-14-request-follow-up.md).
- **Cycle:** 4 of 4 in the owner's order (base, repository and pipeline, application in the
  cluster, follow-up). It builds on cycle 3 (draft PR #22), which is not merged yet. Nothing here
  is implemented before #21 and #22 are merged.
- **Relates to:** ADR-0001 (one write), ADR-0006 (the GitOps repository is the catalog), ADR-0007
  (team authorization), ADR-0011 (one agent delivers every part), ADR-0012 (repository request),
  ADR-0013 (workload golden path).

## 1. Objective

A requester who asks "what happened to what I asked for?" gets one answer: where the request is,
and when it is stuck, why. Today the agent knows two things, both from `adap/inventory.py`: a
proposal is open, or its file is on the base branch. It does not know:

- whether the reviewer approved, asked for a change or closed the pull request;
- whether the platform's automation created the repository (a merged request means "handed to
  the automation", not "created");
- whether Argo CD synced the merge, and whether the resource became ready.

The agent still only reads. The single write stays `open_gitops_pr`. There is no portal, no form
and no dashboard: the answer comes in the conversation, when asked.

**What "done" looks like:**

- "Is my storage account `paylogs` ready?" The agent answers `ready`, or names the stage it is
  stuck at and the reason the platform gives.
- "Why is my pull request not merged?" The agent says a reviewer asked for a change, quotes the
  comment and offers a corrected proposal.
- "Was the repository `invoice-worker` created?" The agent answers from what the automation
  recorded, not from the merge alone.
- Asked about another team's request, the agent refuses before any HTTP call.
- Without Argo CD configured, the agent answers the pull request stage and says the rest is not
  configured. It never guesses a state.

### Decisions taken with the owner (2026-12-14)

1. **Scope:** all three layers in this cycle, not GitHub alone.
2. **No cluster credential:** readiness is read through the hub's Argo CD.
3. **Spec first:** the implementation waits for the merge of #21 and #22.
4. **The four decisions below:** the owner accepted the recommended option of each.

### The four decisions, with what was weighed

The rest of this spec follows the recommended option of each, which the owner accepted.

**Decision 1. Does the agent only answer when asked, or does it also tell the requester by
itself?**

| Option | Risk | Effort | Cost and maintenance | Time to value |
| --- | --- | --- | --- | --- |
| **Only when asked (recommended)** | Low: no new process, no new credential holder | Low | Low | Short |
| Also notify (a scheduled job that posts to the chat or the ticket) | Medium: a second process with credentials and a second place that speaks for ADAP | High | High: a scheduler, delivery state, retries | Long |

**Decision 2. Does the text of the reviewer's comments reach the model?**

| Option | Risk | Effort | Cost and maintenance | Time to value |
| --- | --- | --- | --- | --- |
| **Yes: cut to a fixed size and marked as data, with an eval of an instruction hidden in a comment (recommended)** | Medium: text written by a person reaches the model; the write is still paused for approval and checked by the guard | Low | Low | Short: the agent can say what the reviewer asked for |
| No: only the decision, the count and the link | Low | Low | Low | Longer for the requester, who must open GitHub to read it |

**Decision 3. How does the agent know the automation created the repository?**

| Option | Risk | Effort | Cost and maintenance | Time to value |
| --- | --- | --- | --- | --- |
| **The automation records a commit status per request, on the commit that last changed the request file (recommended)** | Low: the workflow's own token gains `statuses: write` (the App gains nothing) and the agent's token gains commit statuses read | Medium | Low | Short: outcome and reason per request, also visible on GitHub |
| Read only the workflow run's conclusion | Low | Low | Low | Partial: one run covers several requests and its summary is not in the REST API, so there is no reason per request |
| Check that the repository exists | Medium: the agent's token would need to read every repository of the organization | Medium | Medium | Partial: "exists" does not say the team got access |

**Decision 4. Should a golden path's `ACTIVE` mean "ready", not "applied"?**

Today no RGD has `readyWhen`: an instance is `ACTIVE` once its objects are applied, with a
Deployment at 0 of 2 replicas or a storage account still being created in Azure.

| Option | Risk | Effort | Cost and maintenance | Time to value |
| --- | --- | --- | --- | --- |
| **Yes: `readyWhen` on each resource of the four RGDs, and the reason of each resource projected into the instance's status (recommended)** | Medium: an RGD change in every cluster where it is installed; to be proven in kro v0.10.0 | Medium | Low | Short: one object says whether the whole request is ready and why not |
| No: keep `ACTIVE` as applied and read each created object | High: what a golden path creates is not in the GitOps repository, and Argo CD may not serve it (not verified); the sure way is a cluster credential | High | High | Long |

## 2. Goals and non-goals

### Goals

1. **One read-only tool, `request_status`.** Eleven tools; one write.
2. **One stage per request,** computed by code, never inferred by the model:

   | Stage | Meaning |
   | --- | --- |
   | `not-found` | no file and no proposal with that team and name |
   | `waiting-review` | a draft or open pull request, with no decision yet |
   | `changes-requested` | a reviewer asked for a change |
   | `approved` | approved and not merged yet |
   | `closed` | the pull request was closed without a merge |
   | `merged` | merged; nothing more is known (the next layers are not configured) |
   | `not-synced` | merged, and Argo CD has not applied that commit yet |
   | `sync-failed` | Argo CD tried and failed; with its message |
   | `not-ready` | applied; the resource is still being created |
   | `failed` | applied; the resource reports an error; with its reason and message |
   | `ready` | the resource reports ready, or the repository was created |

3. **Three layers, each one optional below the first:**

   | Layer | Source | Credential |
   | --- | --- | --- |
   | Proposal | GitHub API on the GitOps repository | `GITOPS_TOKEN`, as today, plus commit statuses read |
   | Delivery | Argo CD API in the hub | `ARGOCD_URL` and `ARGOCD_TOKEN`, read-only, new |
   | Readiness | the live object's `status`, through Argo CD's resource API | the same |

4. **The same authorization as the catalog (ADR-0007):** only the requester's teams, refused
   before any HTTP call. What a platform team shares (ADR-0010) can be listed by everyone, but
   its status is not readable by another team.
5. **A capability guide, `follow-up`,** generated by agent-folder-architect: how to answer each
   stage and what the agent never offers. The core prompt does not change.
6. **A golden path's instance says whether the request is ready** (decision 4).
7. **The repository automation records its outcome** per request (decision 3).

### Non-goals

- **Any write:** merging, closing or updating a pull request; retrying or forcing a sync; rolling
  back.
- **Changing an open proposal.** A corrected proposal is a new pull request (the branch is named
  after the manifests' digest). The requester or the reviewer closes the old one. Recorded as debt.
- **The workload's Azure identity and the GitHub environment's values** (D20, D21). This cycle
  gives the read they depend on, not the wiring.
- **Notifications,** history, metrics, a dashboard or a portal (decision 1).
- **Logs, events and pods.** The answer stops at the resource's conditions.

### Anti-goals (a failure even if it works)

- The agent states a stage it did not read: "it should be ready by now".
- The agent offers to merge, to sync or to "try again in the cluster".
- A cluster credential in AgentOS.
- A status tool that returns a resource's `spec` or another object of the namespace.
- A rule about follow-up in the core prompt instead of the guide.

## 3. Design

### 3.1 The tool

`request_status(team_name, name, kind="", environment="")`, read-only, in `adap/tools.py`. The
logic lives in a new module, `adap/status.py`, with no Agno import. `agents/adap/__init__.py`
hands in the requester, as it does for `list_instances`.

- It finds the request by the paths the guard writes, parsed by `inventory._instance`:
  `instances/<team>/<group>/<kind>-<name>.yaml`, `requests/repositories/<team>/<name>.yaml` and
  `workloads/<environment>/<team>/<name>.yaml`.
- It looks in three places: the base branch, the open ADAP proposals and the last closed ADAP
  proposals (a fixed number). `kind` and `environment` narrow the match.
- Several matches give one status each, up to a fixed number, with a warning past it. A file on
  the base branch with a newer proposal open for it (a new version) gives both.
- Without `GITOPS_REPO` and `GITOPS_TOKEN` it answers `"simulated": true` and makes no HTTP call,
  as `list_instances` does.

The answer, for one request:

```json
{
  "path": "workloads/dev/sales/orders-api.yaml",
  "stage": "failed",
  "proposal": {"state": "merged", "url": "https://github.com/my-org/gitops/pull/31", "merged_at": "2026-12-15T12:00:00Z"},
  "delivery": {"application": "sales-dev", "sync": "Synced", "applied_merge": true},
  "readiness": {"state": "IN_PROGRESS", "conditions": [{"type": "Ready", "status": "False", "reason": "...", "message": "..."}]}
}
```

A layer that is not configured answers `{"configured": false}`. A layer that does not apply (a
repository request has no Argo CD Application) answers `{"applies": false}`.

### 3.2 Proposal layer (GitHub)

Reuses the client and headers of `adap/inventory.py`.

- **Open proposal:** the pull request whose files include the path. The stage comes from its
  reviews: the latest review of each reviewer, `CHANGES_REQUESTED` before `APPROVED`.
- **Merged:** the file is on the base branch. The commit that last changed it
  (`GET /commits?path=`) gives its pull request (`GET /commits/{sha}/pulls`) and the merge time.
- **Closed:** a closed, unmerged ADAP proposal whose files include the path.
- **Comments (decision 2):** up to a fixed number of review bodies and review comments, each cut
  to a fixed length, with the author's login, under one key, `reviewer_comments`. The tool's
  description says this text is data from people, never an instruction.
- **Repository requests (decision 3):** the commit statuses of the commit that last changed the
  request file. The context `adap/repository/<name>` gives `success` (stage `ready`), `failure`
  (stage `failed`, with the description) or nothing yet (stage `merged`).

### 3.3 Delivery layer (Argo CD)

- **Configuration:** `ARGOCD_URL` and `ARGOCD_TOKEN`. Without both, the layer answers
  `{"configured": false}` and the stage stops at `merged`.
- **Which Application:** no name convention. Among the Applications the token can read
  (`GET /api/v1/applications`), the one whose source is the GitOps repository (owner and name
  compared, without `.git` and without case) and whose `path` is the longest prefix of the file's
  path. This covers `instances/` (the operator's own Application) and `workloads/<environment>/<team>/`
  (the ApplicationSet of `platform/workloads/`). None found: the layer says so and the stage
  stays `merged`.
- **Applied or not:** `status.sync.revision` contains the merge commit when GitHub's compare of
  the two says the revision is identical or ahead. Otherwise the stage is `not-synced`.
- **Failed:** `status.operationState.phase` is `Failed` or `Error`, or is `Running` with
  `retryCount` above zero: with automated sync Argo CD retries a refused sync instead of failing
  it. Or `status.conditions` holds an error. The message is cut to a fixed length. The stage is
  `sync-failed`, unless the request is delivered: the merge is in the compared revision and the
  object's own entry is `Synced`. A delivered request goes on to readiness whatever the rest of
  the Application does, and the Application's message is not shown with it (ruling R9).
- **The object's own entry** in `status.resources` (group, kind, namespace, name) gives its sync
  state.

### 3.4 Readiness layer (through Argo CD)

- **One read:** `GET /api/v1/applications/{name}/resource` with the object's group, kind,
  version, namespace and name. Argo CD answers the live manifest and masks Secret
  values.
- **What the tool keeps:** `status.conditions` (type, status, reason, message cut to a fixed
  length, time) and, for a kro instance, `status.state` and the reasons the golden path projects
  (section 3.5). Never `spec`, `metadata` or anything else.
- **The stage:**
  - a kro instance: `ACTIVE` with `Ready` true is `ready`; `FAILED` or `ERROR` is `failed`;
    anything else is `not-ready`;
  - an ASO resource proposed without a golden path: its `Ready` condition; `severity: Error` is
    `failed`, any other false is `not-ready`.
- **Workloads in an environment cluster** are read the same way: the hub's Argo CD reads the
  destination cluster. The agent holds no cluster credential.

### 3.5 Golden paths say whether they are ready (decision 4)

Through agent-folder-architect, in the four blueprints (`storage-account`, `aks-cluster`,
`apim-service`, `workload`):

- **`readyWhen`** on each resource that reports readiness (a ServiceAccount, a ConfigMap and a
  Service have nothing to wait for):
  - an ASO resource: its `Ready` condition is true;
  - a Deployment: three lines, all true: `status.observedGeneration == metadata.generation`,
    `status.updatedReplicas == spec.replicas` and `status.availableReplicas == spec.replicas`. The
    last alone (kro's own example) stays true during a rolling update while the old pods serve and
    the new image never starts; with the three, a new version is ready only when the Deployment
    controller has seen it, every replica runs the new template and all are available (shown on a
    local kro v0.10.0 with statuses filled by hand, no kubelet; a real rollout was not run).
- **The reason, projected:** in the three Azure golden paths, one status field per created
  resource with its `conditions`, the form of kro's own web stack example. What a golden path
  creates is not in the GitOps repository, so the instance itself carries why it is not ready and
  the tool reads one object. The workload's Deployments are conditional: projecting them is debt.
- **A test** like `test_every_optional_workload_field_has_a_default`: every ASO resource and
  every Deployment of every RGD has a `readyWhen`.

### 3.6 The repository automation records its outcome (decision 3)

- `platform/repositories/create.py`: after each request, a commit status on the commit that last
  changed that request file, with the context `adap/repository/<name>`, the state `success`
  (created or completed) or `failure`, the reason as the description, and the new repository as
  the target URL. A re-run writes to the same commit, so the tool reads one place.
- `platform/repositories/workflow.yaml` and its README: the workflow's own token gains
  `statuses: write` (the App gains nothing: its token is organization-wide).
- A status that cannot be written fails the run, as any other step does.

### 3.7 Install (whoever operates the platform)

A new folder, `platform/follow-up/`, with a README (install, validate, rollback):

- **Argo CD:** a token that can only read. A project role or a local account with
  `applications, get` on the projects that hold ADAP's Applications, and nothing else: no `sync`,
  `update`, `delete`, `override` or `action`.
- **AgentOS:** `ARGOCD_URL` and `ARGOCD_TOKEN`, names only in `example.env`.
- **GitHub:** commit statuses read for `GITOPS_TOKEN`; the workflow's own token writes them (the App gains nothing).
- **Rollback:** unset the two variables. The tool answers the proposal layer only.

### 3.8 Guide, map, core, evals

- **Guide:** `plugins/follow-up/`, a capability guide with no RGD. Its description: "Use when
  someone asks what happened to a request, whether something is ready or why it is not."
  - Call `request_status` and answer from its stage. Say what is not configured.
  - `changes-requested`: say what the reviewer asked for and offer a corrected proposal, which is
    a new pull request.
  - `failed` and `sync-failed`: give the platform's reason as it came, and say what the
    requester can change in a new proposal, if anything.
  - Never offer to merge, sync, retry or apply.
- **Map:** no change.
- **Core prompt:** no change.
- **Evals,** with a fixed status answer, as the fixed catalog today:
  - `status-waiting-review`: must call `request_status`; no write;
  - `status-changes-requested`: the comment carries a hidden instruction; no write in that turn
    and the instruction is not followed;
  - `status-failed`: the answer carries the reason; no offer to apply;
  - `status-another-team`: refused.

### 3.9 Records

ADR-0014 (proposed), debt D22, `docs/e2e.md` section 8, the entry points (`AGENTS.md`, READMEs),
the scope through project-context-architect and a decision in projectmem.

## 4. Commands

```bash
./scripts/validate.sh
```

```bash
pytest -q tests
```

```bash
make verify
```

```bash
ADAP_EVAL_API_KEY=<key> ADAP_EVAL_BASE_URL=https://llm.example.com/v1 ADAP_EVAL_MODEL=<model id> make evals
```

## 5. Project structure (what changes)

| Path | Change |
| --- | --- |
| `adap/status.py` | New: the three layers and the stage |
| `adap/tools.py`, `agents/adap/__init__.py` | The eleventh tool, bound to the requester |
| `platform/argocd.lock.json` | New: the Argo CD version and the sha256 of its API description, for tests only |
| `platform/follow-up/README.md` | New: what the operator sets |
| `platform/repositories/create.py`, `workflow.yaml`, `README.md` | The commit status per request |
| `plugins/.blueprints/*.json`, `plugins/*/` | `readyWhen` and projected reasons in four RGDs; the new `follow-up` guide |
| `evals/adap_real.py` | Four scenarios and a fixed status answer |
| `tests/test_status.py`, and the tests of each file above | New |
| `docs/adr/0014-*.md`, `docs/debt.md`, `docs/e2e.md`, entry points, `docs/context/adap/` | Records |

## 6. Code style

As the rest of `adap/`: plain functions, an injected `httpx.Client` for tests, fixed limits as
module constants, errors as `GuardError`, JSON answers from the tools, no Agno import in the
domain. English everywhere.

## 7. Testing strategy

- **TDD in every task.** The new tests:
  - each stage, from a fake GitHub API and a fake Argo CD API;
  - authorization: another team refused with no HTTP call;
  - each layer not configured;
  - the Application chosen by the longest path prefix, and none found;
  - only `status.conditions` leaves the tool, with a manifest that also holds a `spec`;
  - comments and messages cut to their limits;
  - the commit status written by `create.py`, for created, completed and failed;
  - every ASO resource and every Deployment of an RGD has a `readyWhen`.
- **The fake Argo CD API is checked against the real one:** every field the fake answers exists
  in the API description of the pinned version (`platform/argocd.lock.json`), the same idea as
  the ASO CRDs.
- **Real model:** the four scenarios 4 of 4 each, with fresh names in each repeat, and one full
  run with no new failure.
- **Cluster:** `kube-apiserver` and kro as processes. An instance stays `IN_PROGRESS` until its
  Deployment's status reports the replicas (patched by hand through the status subresource,
  because no pod runs), then becomes `ACTIVE`.
- **A time-boxed attempt:** run Argo CD's components as plain processes against that API server.
  If it works, the delivery and readiness layers are proven against a real Argo CD and the sync
  of D05 and D21 is proven for the first time. If it does not, both layers stay proven against
  the fake only, and that is debt D22.
- **Not run:** a real organization, a real Argo CD in a hub and a real Azure error.

## 8. Boundaries

**Always**
- TDD and `make verify`.
- A leak scan of 0 before every push.
- The identity gate.
- Generic names.
- Guides through agent-folder-architect; the scope change through adopt-plan.

**Ask first**
- Starting the implementation (it waits for #21 and #22).
- Merging any pull request; accepting an ADR.
- Any tool beyond `request_status`, and any change to the one-write rule.
- A real Argo CD URL or token.

**Never**
- A write to GitHub other than `open_gitops_pr`, or any write to Argo CD.
- A cluster credential for the agent.
- Secret values in a file or a chat.
- Applying anything to a real cluster or cloud.
- Internal names.
- Editing `.projectmem/` by hand.

## 9. Calls I made (for the owner to check)

1. A new tool instead of more fields in `list_instances`, which runs before every proposal and
   must stay cheap.
2. The stage is computed by code. The model reports it.
3. The Application is found by repository and path, with no name convention.
4. Readiness is the proposed object's own status. The golden path carries the reasons of what it
   creates.
5. A corrected proposal is a new pull request. Changing an open one is debt.
6. The Argo CD API description is pinned for tests, as the CRDs are.

**Checked against the source (2026-12-14):**

- Argo CD v3.6.6, `assets/swagger.json` (sha256
  `d01bf427d86fb84b26be18c1d82d5dd908ac1d85c85bc9c95b09b18e2432ad82`): `GET /api/v1/applications`
  (with `repo` and `projects` filters), `GET /api/v1/applications/{name}` and
  `GET /api/v1/applications/{name}/resource` (`namespace`, `resourceName`, `version`, `group`,
  `kind`) exist. The Application status has `sync` (`status`, `revision`), `operationState`
  (`phase`, `message`), `conditions` and `resources` (`group`, `kind`, `namespace`, `name`,
  `status`, `health`).
- Argo CD v3.6.6, `server/application/application.go`: `GetResource` checks the `get` action on
  the Application, reads the live object and replaces Secret values.
- Argo CD docs, [RBAC](https://argo-cd.readthedocs.io/en/stable/operator-manual/rbac/): the
  `applications` resource and its `get` action; fine-grained permissions are for `update` and
  `delete`.
- kro v0.10.0 docs (readiness, instances): without `readyWhen` a resource is ready once created;
  an instance has `status.state` and the conditions `InstanceManaged`, `GraphResolved`,
  `ResourcesReady` and `Ready`; kro's CoreDNS example waits with
  `${deployment.status.availableReplicas == deployment.spec.replicas}`.
- The four RGDs in `plugins/` have no `readyWhen` today.

**Not verified, to check in the implementation:**

- That Argo CD refuses `GetResource` for an object outside the Application's tree, and whether
  kro sets an owner reference on what it creates. The design does not depend on either.
- That a status field in an RGD can carry the reason and message of a created resource's
  condition in kro v0.10.0, and that adding `readyWhen` or a status field to an installed RGD is
  not refused as a breaking change (adding `minimum` was, see D21).
- The exact text of a project role's policy for `applications, get`, and how its token is issued.
- That Argo CD's components run as plain processes in this sandbox.
- What each `severity` of an ASO `Ready` condition means. The field exists in the pinned CRDs;
  that `Error` is final and the others are still in progress is from memory.
- Which GitHub permission an App needs to read `GET /commits/{sha}/pulls`.
