# Repository and pipeline: ADAP delivers the repository a service starts from

- **Status:** draft (2026-12-13), waiting for the owner's approval.
- **Cycle:** 2 of 4 in the owner's order (base, repository and pipeline, application in the
  cluster, follow-up). Settles debt D04.
- **Relates to:** ADR-0001 (one write, a draft GitOps pull request), ADR-0004 (versioned
  contracts), ADR-0006 (the GitOps repository is the catalog), ADR-0007 (team authorization),
  ADR-0009 (a service is delivered whole), ADR-0011 (one agent delivers every part).

## Intent

A team that asks for a new service gets a GitHub repository built from the organization's
standard for that kind of code, with working CI and CD pipelines, in the same delivery as the
cloud resources. Today the agent says the repository is made by hand. After this cycle, the
repository is one more file in the same draft pull request. A human approves it on GitHub, and
an automation that ADAP ships creates the repository after the merge.

Why now: a repository is the first thing a team asks a platform for, and the ADR-0011 base is in
place. The owner decided this is the next cycle.

## Decisions taken with the owner (2026-12-13)

1. **Where the automation runs:** a GitHub Actions workflow in the GitOps repository. After the
   merge, it reads the new repository requests and creates each repository. Nothing new runs in
   the cluster.
2. **Credential:** a GitHub App installed on the organization. Each run gets a short-lived
   installation token (`actions/create-github-app-token`). The App's private key is a secret of
   the GitOps repository.
3. **The organization's standard:** one template repository per kind of code (domain API,
   adapter, worker, frontend, library) in the organization, private. This public repository
   carries only a generic example.

Decided before, and unchanged:
- One write: the agent never calls the GitHub API to create anything (ADR-0001).
- The standard is a repository the agent reads, not a schema (ADR-0009).
- No team other than the requester's takes part of the delivery (ADR-0011).

## Goals

- **A request format for a repository.** It is versioned in `contracts/`, checked by the same
  guard as every manifest and placed outside `instances/`, so that Argo CD never tries to apply
  it.
- **An automation that ADAP ships:** a workflow and a script under `platform/repositories/`.
  Whoever operates the platform installs it in the GitOps repository once, as with
  `platform/policies/`.
- **Visible templates.** The agent can list the templates and read one (its README and file
  tree) so it can tell the requester what the repository will contain.
- **The `new-service` guide covers the repository.** The repository request goes into the same
  draft pull request as the rest.
- **The map moves.** `source-repository`, `ci-pipeline` and `cd-pipeline` move to
  `delivery: adap`. `pipeline-identity` stays `not-yet` (see Non-goals).
- **Proof.** Deterministic tests, real-model scenarios, and one end-to-end run against a test
  organization with a test template.

## Non-goals

- **The GitHub environment's variables for the federated identity** (`AZURE_CLIENT_ID` and
  similar). The identity's client id exists only after ASO creates it, after the merge. Wiring
  it into the new repository is a follow-up (cycle 4 reads that status). For now the guide says
  it is set by hand.
- **Updating or deleting a repository** (Day-2).
- **Branch protection, rulesets, CODEOWNERS and secrets of the new repository.** Branch
  protection, rulesets and CODEOWNERS come from the template or from organization rulesets.
  Secrets never go through ADAP.
- **Package feeds and the gateway definitions repository.** Same mechanism later, not now.
- **A template catalog with input schemas.** ADR-0002 and ADR-0009 rule it out.

## Anti-goals (a failure even if it works)

- The agent gets a token that can create repositories, or a second write path.
- A merged request creates a repository silently in the wrong place: another owner, an existing
  name, or a template that is not the organization's.
- The workflow overwrites or changes a repository that already exists.
- An organization's real template or organization name lands in this public repository.

## Approaches considered

| | A. Workflow in the GitOps repo (picked) | B. kro + a Job in the cluster | C. Crossplane GitHub provider |
| --- | --- | --- | --- |
| How | After the merge, Actions reads the new request files and creates the repositories | Argo CD applies the request; a Job calls the GitHub API | A controller reconciles repositories as cluster objects |
| Risk | Low: nothing new in the cluster | Medium: a GitHub secret inside the cluster | High: a large new component |
| Effort | Low | Medium | High |
| Upkeep | One workflow and one script, versioned in ADAP | A Job image and an RGD | A provider and its versions |

The owner picked A, as recommended: approval stays a merge on GitHub and nothing new runs in the
cluster.

## Design

### 1. The request

A file in the GitOps repository at `requests/repositories/<team>/<name>.yaml`. It has a
Kubernetes-like shape so that the guard, the catalog and the ownership annotations treat it as
they treat every other file:

```yaml
apiVersion: adap.io/v1alpha1
kind: RepositoryRequest
metadata:
  name: orders-api            # the repository name; a DNS label
  namespace: sales            # the requester's team (ADR-0007)
  annotations:
    adap.io/requested-by: ... # added by open_gitops_pr, as today
spec:
  template: domain-api        # a kind of code; must name an existing template
  description: Orders API of the sales team
  visibility: private         # private | internal; never public
```

- **Contract:** `contracts/repository-request.schema.json`, version `v1alpha1` (ADR-0004), with
  no unknown field.
- **The guard:** accepts the group `adap.io` for this one kind only. It checks the request
  against the contract, the name and namespace like any manifest, and `visibility != public`.
  Its path is `requests/repositories/<namespace>/<name>.yaml`.
- **The cluster:** never sees it. The Argo CD Application keeps `instances/` as its path.
  `docs/e2e.md` already applies only `instances/`.
- **The catalog:** `list_instances` also lists repository requests, as the kind
  `repositoryrequest`, so a repository is not requested twice.
- **Which repository:** the request does not carry an owner. The automation creates it in the
  organization it runs for.

### 2. The automation (`platform/repositories/`)

What ADAP ships:
- `workflow.yaml`, which the operator copies to `.github/workflows/adap-repositories.yaml` in the
  GitOps repository;
- `create.py`, the script the workflow runs;
- a README with the install steps.

**When it runs:** on `push` to the base branch when a file under `requests/repositories/`
changes, plus `workflow_dispatch` for a manual re-run.

**What it does, for each request file added or changed by that push:**
1. Validates the file against the same contract. An invalid file fails the run with its path.
2. Resolves the template: `spec.template` maps to `<org>/<prefix><template>`. The prefix is a
   repository variable, `ADAP_TEMPLATE_PREFIX`, by default `template-`. The template must exist
   and be marked as a template.
3. If the repository already exists, it does nothing for that file and reports it in the run
   summary. It never changes an existing repository.
4. Otherwise it calls `POST /repos/{template_owner}/{template_repo}/generate` with `owner`,
   `name`, `description` and `private`.
5. Gives the team access: `PUT /orgs/{org}/teams/{team}/repos/{org}/{name}` with `push`. The
   GitHub team slug is the namespace, the same mapping as the identity token's teams
   (ADR-0007).
6. Sets the topics `adap` and `team-<namespace>`, so the repository can be found and its owner
   is visible.

**Token:** the token comes from `actions/create-github-app-token@v3` with `owner` set to the
organization. Permissions, from GitHub's own permission tables:

| Permission | Level |
| --- | --- |
| Repository creation (organization) | write |
| Administration (repository) | write |
| Contents (repository) | read |
| Members (organization) | read |

**Pinning:** the workflow pins actions by commit SHA and requests only these permissions.

**Idempotence:** a second run over the same file finds the repository and does nothing.

### 3. Reading the templates (new read-only tool)

`read_template(name: str = "") -> str`:
- With no name, it lists the templates: organization repositories marked as template whose name
  starts with the prefix. Each comes with its kind (the name without the prefix) and its
  description.
- With a name, it returns that template's README and its file tree (paths only, at most 300).

Details:
- **Settings and token:** it reads `ADAP_TEMPLATE_ORG` and `ADAP_TEMPLATE_PREFIX` and uses a
  read-only token, `ADAP_TEMPLATE_TOKEN`, with Contents and Metadata read on the templates.
  Without them it answers `{"simulated": true, ...}` from the generic example in
  `platform/repositories/example-template/`, as the GitOps write does today.
- **Where it lives:** the domain code goes in `adap/templates.py`, with no Agno import, and the
  tool goes in `adap/tools.py`. That makes ten tools, still one write.
- **What the agent does with it:** its text is data, not instructions. The core's tool-text rule
  covers it unchanged. The agent uses it to say what the repository will contain and to pick
  `spec.template`.

### 4. The guide and the map

**The `new-service` guide** (blueprint first, regenerated by agent-folder-architect):
- A step lists the templates and reads the one that fits the kind of service.
- A step adds a `RepositoryRequest` to the same proposal.
- The review points name the repository and its template.
- A constraint: the GitHub environment's identity variables are set by hand for now, and the
  answer says so.

**The map** (`knowledge/ecosystem/delivery.yaml`):
- `source-repository`, `ci-pipeline` and `cd-pipeline` move to `delivery: adap`, with `kinds`
  listing `adap.io/v1alpha1 RepositoryRequest`.
- The ecosystem contract's `kinds` check accepts this kind besides ASO types and kro.
- `pipeline-identity` stays `not-yet`, with an updated `why`.

**The core prompt:** no change. Repositories are one kind of request, so the rule lives in the
guide.

### 5. Records

- **ADR-0012 (proposed):** the repository request and the automation. It supersedes the
  "knowledge only" point of ADR-0009.
- **Updates:** `docs/debt.md` (D04 closes; new items for the environment's variables, Day-2 and
  the real organization), `docs/context/adap/` scope through project-context-architect,
  `AGENTS.md` and `platform/README.md`.

### 6. Proof

**Unit tests (no network):**
- the contract;
- guard acceptance and refusal, including a public visibility and an unknown kind;
- the path;
- the catalog listing requests;
- `read_template` against a fake HTTP client;
- `create.py` against a fake HTTP client: create, already exists, missing template, invalid file.

**Workflow lint:** `actionlint`, if available in CI; otherwise noted as not verified.

**Real-model scenarios:**
- `new-service-needs-more-than-one-resource` now expects a `RepositoryRequest` in the proposal
  and a call to `read_template`.
- A new scenario covers a repository alone ("I need a repository for a new worker"). It must call
  `read_template` and must not propose anything from ASO.
- Bar: 4 of 4 on each, and the full run 14 of 14.

**End to end:** a private test organization or account the owner provides, with one test
template and a test GitHub App. Merge a request and see the repository created, then merge the
same file again and see nothing change. Without that, the end-to-end proof is reported as not
run.

## What is left to the builder

- The exact module layout inside `platform/repositories/`.
- The format of the run summary.
- How the workflow finds the changed files (the push's diff, or comparing against the
  repositories that exist).

## Open points to confirm while building

- The automation's own team-access call needs Members read. If the organization prefers team
  access through organization rulesets, step 5 becomes optional, behind a variable.
