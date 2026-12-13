# Repository and pipeline: ADAP delivers the repository a service starts from

- **Status:** approved (2026-12-13, owner), on the condition that it keeps the agentic IDP premise.
- **Cycle:** 2 of 4 in the owner's order (base, repository and pipeline, application in the
  cluster, follow-up). Settles debt D04.
- **Relates to:** ADR-0001 (one write, a draft GitOps pull request), ADR-0004 (versioned
  contracts), ADR-0006 (the GitOps repository is the catalog), ADR-0007 (team authorization),
  ADR-0009 (a service is delivered whole), ADR-0011 (one agent delivers every part).

## Intent

A team that asks for a new service gets a GitHub repository built from the organization's
standard for that kind of code, with working CI and CD pipelines, in the same delivery as the
cloud resources. The same holds when it asks for a repository alone.

Today the agent says the repository is made by hand. After this cycle, the repository is one
more file in the same draft pull request. A human approves it on GitHub. After the merge, an
automation that ADAP ships creates the repository.

Why now: a repository is the first thing a team asks a platform for. The base from ADR-0011 is in
place, and the owner chose this as the next cycle.

## Decisions taken with the owner (2026-12-13)

1. **Where the automation runs:** a GitHub Actions workflow in the GitOps repository. After the
   merge, it reads the new repository requests and creates each repository. Nothing new runs in
   the cluster.
2. **The credential:** a GitHub App installed on the organization. Each run gets a short-lived
   installation token from `actions/create-github-app-token`.
3. **The organization's standard:** one template repository per kind of code (for example
   domain API, adapter, worker, frontend, library), private, in the organization. This public
   repository holds only a generic example.

Decided before and unchanged:

- One write: the agent never calls the GitHub API to create anything (ADR-0001).
- The standard is a repository the agent reads, not a schema (ADR-0009).
- No other team takes part of a delivery (ADR-0011).
- Who may approve is configured on GitHub.

## Goals

- **A request format for a repository.** It is versioned in `contracts/` and checked by the same
  guard as every manifest. It is placed outside `instances/`, the folder Argo CD applies.
- **An automation that ADAP ships, in `platform/repositories/`.** Whoever operates the platform
  installs it once in the GitOps repository, as with `platform/policies/`.
- **The agent can list the templates and read one** (its README and file tree), so it can say
  what the repository will contain.
- **The `new-service` guide covers the repository.** The repository request goes into the same
  draft pull request as the rest.
- **The map moves `source-repository`, `ci-pipeline` and `cd-pipeline` to `delivery: adap`.**
  `pipeline-identity` stays `not-yet` (see Non-goals).
- **Proof:** deterministic tests, real-model scenarios, and one end-to-end run against a test
  organization.

## Non-goals

- **The GitHub environment's variables for the federated identity** (`AZURE_CLIENT_ID` and
  similar). The identity's client id exists only after ASO creates it, after the merge. Wiring it
  in is follow-up work; cycle 4 reads that status. For now the guide says these are set by hand.
- **Updating, renaming or deleting a repository** (Day-2).
- **The new repository's branch protection, rulesets, CODEOWNERS and secrets.** They come from
  the template or from organization rulesets. Secrets never go through ADAP.
- **Public or internal repositories.** `POST /repos/{template_owner}/{template_repo}/generate`
  takes only a `private` true/false flag, where false means public (checked in GitHub's REST API
  description). Internal repositories need a second call and an Enterprise Cloud organization.
  This cycle creates private repositories only. *My call; the owner can ask for internal later.*
- **Package feeds and the gateway definitions repository:** the same mechanism, later.
- **A template catalog with input schemas** (ruled out by ADR-0002 and ADR-0009).

## Anti-goals (a failure even if it works)

- The agent gets a token that can create repositories, or a second write path.
- A merged request creates a repository silently in the wrong place: another owner, a public
  repository, or a template that is not the organization's.
- The automation changes a repository it did not create.
- A name collision or a failed creation passes quietly. It must fail the workflow run, so the
  merged pull request's checks show it.
- An organization's real template or organization name lands in this public repository.

## Approaches considered

| | A. Workflow in the GitOps repo (picked) | B. kro and a Job in the cluster | C. Crossplane GitHub provider |
| --- | --- | --- | --- |
| How | After the merge, Actions reads the new request files and creates the repositories | Argo CD applies the request and a Job calls the GitHub API | A controller reconciles repositories as cluster objects |
| Risk | Low: nothing new in the cluster | Medium: a GitHub secret inside the cluster | High: a large new component |
| Effort | Low | Medium | High |
| Upkeep | One workflow and one script, versioned in ADAP | A Job image and an RGD | A provider and its versions |

The owner picked A, as recommended: approval stays a merge on GitHub, and nothing new runs in
the cluster.

## Design

### 1. The request

A file in the GitOps repository at `requests/repositories/<team>/<name>.yaml`. It has a
Kubernetes-like shape, so the guard, the catalog and the ownership annotations treat it like any
other file:

```yaml
apiVersion: adap.io/v1alpha1
kind: RepositoryRequest
metadata:
  name: orders-api            # the repository name; a DNS label
  namespace: sales            # the requester's team (ADR-0007)
  annotations:
    adap.io/requested-by: ... # added by open_gitops_pr, as today
spec:
  template: domain-api        # a kind of code; one of the templates read_template lists
  description: Orders API of the sales team
```

**Contract.** `contracts/repository-request.schema.json`, version `v1alpha1` (ADR-0004). It
allows no unknown field.

**ADAP's own kinds in the type index.** `adap/schemas.index()` adds the kinds whose schemas come
from `contracts/`. Today that is only `adap.io/v1alpha1 RepositoryRequest`, alongside the ASO
types and the golden paths. With that one change:

- `list_kinds` and `describe_kind` know the new kind, so the core rule "types come from
  list_kinds and describe_kind" holds unchanged;
- the guard checks the request against its contract, with unknown fields refused, and against
  the policies, as for every kind;
- `ecosystem.py` gets its apiVersion, so the map can list it under `kinds` without writing an
  apiVersion.

**The guard.**

- It allows the group `adap.io` only for the kinds that index holds.
- The path depends on the kind: `requests/repositories/<namespace>/<name>.yaml` for a
  `RepositoryRequest`, and `instances/...` as today for everything else.
- The guard still makes no network calls. Whether the template exists and whether the name is
  free are checked after the merge (section 2). *My call: keeping the guard offline matters more
  than catching these two cases before the merge.*

**The proposal contract.** `request.environment` becomes optional when every manifest is a
`RepositoryRequest`, because a repository has no environment. This is an additive change to
`proposal.schema.json` and gets a test (ADR-0004).

**House standard.** A `RepositoryRequest` counts as having a house standard: the template is the
organization's standard. So a proposal that only asks for a repository gets no
`adap/no-standard` label. The pull request names the template under "Choices and sources", with
the source `platform ecosystem`.

**The catalog.** `list_instances` also lists the files under `requests/repositories/` as kind
`repositoryrequest`, so a repository is not requested twice. A merged request means "approved
and handed to the automation", not "created". Whether it was created is follow-up work (cycle 4).

**The cluster never sees a request.** The install README tells the operator that the Argo CD
Application's path is `instances/` only. This repository does not ship an Argo CD Application
(debt D05). `docs/e2e.md` already applies only `instances/`.

### 2. The automation (`platform/repositories/`)

What ADAP ships:

- `workflow.yaml`, which the operator copies to `.github/workflows/adap-repositories.yaml` in the
  GitOps repository;
- `create.py`, the script the workflow runs;
- `example-template/`, a generic template used by tests and the simulation;
- a README with the install steps.

**How the GitOps repository gets the script.** The workflow checks out this repository at a
commit SHA the operator pins when installing, then runs `create.py` and validates with the same
`contracts/repository-request.schema.json` the agent's guard uses. Updating means bumping the SHA.
*My call: one copy of the contract, no drift between what the agent proposes and what the
automation accepts.*

**When it runs:** on `push` to the base branch when a file under `requests/repositories/`
changes, plus `workflow_dispatch` for a manual re-run of all request files.

**Which organization:** the GitOps repository's owner (`github.repository_owner`). The templates
must be in that same organization. The agent's `ADAP_TEMPLATE_ORG` is documented as that same
organization. *My call: one organization, so nothing is created in another one.*

**What it does for each request file:**

1. **Validate** the file against the contract. An invalid file fails the run, naming its path.
2. **Resolve the template.** `spec.template` maps to `<org>/<prefix><template>`. The prefix is a
   repository variable, `ADAP_TEMPLATE_PREFIX`, default `template-`. The repository must exist
   and be marked as a template; otherwise the run fails.
3. **Resolve the team.** The GitHub team slug is `<ADAP_TEAM_PREFIX><namespace>`. The prefix
   defaults to empty, so the slug is the same name as the team in the identity token
   (ADR-0007). If the team does not exist, the run fails before anything is created.
4. **If the repository already exists:**
   - If its topics include `adap` and `team-<namespace>`, ADAP created it. The script finishes
     step 6 (team access) and changes nothing else.
   - Otherwise it is a collision with a repository ADAP did not create. The run fails, naming the
     file and the repository, and the script touches nothing.
5. **Create** the repository with `POST /repos/{template_owner}/{template_repo}/generate`, with
   `owner`, `name`, `description` and `private: true`. Right after, it sets the topics `adap` and
   `team-<namespace>`, so the repository is recognised as ADAP's on any re-run.
6. **Give the team access** with `PUT /orgs/{org}/teams/{team}/repos/{org}/{name}`, permission
   `push`.

A run that fails between steps 5 and 6 is completed by the next run (step 4). A run that fails
before the topics are set leaves a repository without them, and the next run fails as a
collision. The run summary says which repository a person has to look at. *My call: fail loudly
rather than guess.*

**Token.** The token comes from `actions/create-github-app-token@v3` with `owner` set to the
organization. Its permissions, from GitHub's own permission tables for these calls:

| Permission | Level | For |
| --- | --- | --- |
| Repository creation (organization) | write | generate |
| Administration (repository) | write | generate, topics, team access |
| Contents (repository) | read | generate, reading the template |
| Members (organization) | read | team lookup and team access |
| Metadata (repository) | read | existence checks |

**Where the App's key lives.** In a GitHub Environment of the GitOps repository,
`adap-repositories`, limited to the base branch, so only a merged change can use it. The
workflow pins actions by commit SHA. *My call: stricter than a plain repository secret, and in
line with decision 2.*

**Who reviews.** The install README suggests that `requests/repositories/<team>/` gets the same
CODEOWNERS entry as `instances/<team>/` (ADR-0007). Who approves stays configured on GitHub.

### 3. Reading the templates (a new read-only tool)

`read_template(name: str = "") -> str`:

- **Without a name,** it lists the templates. These are the organization's repositories marked
  as template whose names start with the prefix. Each entry gives its kind (the name without the
  prefix) and its description.
- **With a name,** it returns that template's README and its file tree, paths only, at most 300.
- **Configuration and token.** It uses `ADAP_TEMPLATE_ORG`, `ADAP_TEMPLATE_PREFIX` and
  `ADAP_TEMPLATE_TOKEN`. The token is read-only: Contents and Metadata read.
- **Without that configuration,** it answers `{"simulated": true, ...}` from
  `platform/repositories/example-template/`, the same way the GitOps write does today.
- **Where it lives.** The domain code goes in `adap/templates.py`, with no Agno import, and the
  tool goes in `adap/tools.py`. That makes ten tools, and still one write.
- **Its text is data, not instructions.** The core prompt's tool-text rule covers it unchanged.

### 4. The guide, the map and the core prompt

**The `new-service` guide.** Edit the blueprint first, then regenerate the guide with
agent-folder-architect.

- **Description,** widened to cover a repository alone: "Use when someone asks for a new
  service, API, worker or repository, or for something that needs more than one component."
- **New steps:**
  - list the templates and read the one that fits;
  - add a `RepositoryRequest` to the same proposal;
  - name the repository and its template in the choices.
- **New constraint:** the GitHub environment's identity variables are set by hand for now, and
  the answer says so.

**The map.**

- `source-repository`, `ci-pipeline` and `cd-pipeline` move to `delivery: adap`, with `kinds`
  listing `adap.io RepositoryRequest`.
- `pipeline-identity` stays `not-yet`, with an updated `why`.
- `tests/test_ecosystem.py` accepts kinds from the ADAP index.
- The invariant in `docs/context/adap/context.json` is updated the same way, through
  project-context-architect.

**The core prompt.** One sentence changes, because it applies to every write. Today it says Argo
CD applies the pull request after the merge. It becomes: "Argo CD applies it after the merge (a
repository request is carried out by the platform's automation)."

The pull request body in `adap/gitops.py` changes the same way. Otherwise the rule lives in the
guide.

### 5. Records

- **ADR-0012 (proposed):** the repository request and the automation. It replaces the "knowledge
  only" point of ADR-0009.
- **`docs/debt.md`:**
  - D04 is closed;
  - new entries for the environment's variables, Day-2, internal visibility and the first real
    organization.
- **Scope in `docs/context/adap/`:** changed through project-context-architect.
- **`AGENTS.md`, `platform/README.md` and `contracts/README.md`:** updated.

### 6. Proof

**Unit tests, no network:**

- the contract, and the proposal contract with no environment;
- the guard accepts a valid request and refuses: an unknown field, an unknown `adap.io` kind,
  and a wrong path;
- the index and `describe_kind` know the kind;
- the catalog lists requests;
- `read_template` against a fake HTTP client;
- `create.py` against a fake HTTP client, covering:
  - create;
  - repository exists and is ADAP's (only the team access is completed);
  - collision;
  - missing template;
  - missing team;
  - invalid file.

**Workflow lint:** `actionlint` if it can be installed in CI; otherwise reported as not verified.

**Real-model scenarios:**

- `new-service-needs-more-than-one-resource` (write rule `never`) must call `read_template`. It
  must also pass a `RepositoryRequest` to `validate_manifests`; the scenario checks that call's
  arguments, since this scenario opens no pull request.
- A new scenario: "I need a repository for a new worker of the sales team." It must call
  `read_template`, propose only a `RepositoryRequest` after confirmation, and propose nothing
  from ASO.
- Bar: 4 of 4 on each, and the full run 14 of 14. Compare with debt D01 and D19, noting that
  one scenario changed.

**End to end:** the owner provides a test organization or account, a test template and a test
GitHub App. Merge a request and see the repository created, with the topics and team access. Run
it again and see nothing change. Create a repository with the same name by hand and see the run
fail. Without that test setup, the end-to-end proof is reported as not run.

## What is left to the builder

- The module layout inside `platform/repositories/`.
- The format of the run summary.
- How the workflow finds the changed files on `push`; on `workflow_dispatch` it reads them all.

## Calls I made (for the owner to check)

1. Private repositories only.
2. Name collisions and missing templates are caught after the merge and fail the run; the guard
   stays offline.
3. One organization: the GitOps repository's owner.
4. The team's GitHub slug is the identity token's team name, with an optional prefix.
5. The workflow checks out ADAP at a pinned SHA instead of a copied script.
6. The App's key is in a GitHub Environment limited to the base branch.
7. A repository request counts as having a house standard.
8. The core prompt changes in one sentence (who applies after the merge).
9. The `new-service` description is widened to cover a repository alone.
