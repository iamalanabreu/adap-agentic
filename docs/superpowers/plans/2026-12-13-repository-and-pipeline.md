# Repository and Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** ADAP delivers a service's GitHub repository through the same draft GitOps pull request:
a `RepositoryRequest` the guard checks, a read-only `read_template` tool, and a workflow that
creates the repository from the organization's template after the merge.

**Architecture:**

- ADAP's own kinds come from `contracts/` into the same type index as ASO and kro. The guard,
  `list_kinds`, `describe_kind` and the map then treat `adap.io/v1alpha1 RepositoryRequest` like
  any other type.
- The request lives at `requests/repositories/<team>/<name>.yaml`, outside the folder Argo CD
  applies.
- `platform/repositories/` ships the workflow and the `create.py` script. The GitOps repository
  runs them with a GitHub App token, at an ADAP commit pinned by the operator.

**Tech Stack:**

- Python 3.14 and httpx (tests with `httpx.MockTransport`), plus jsonschema and PyYAML.
- GitHub REST API and GitHub Actions (`actions/create-github-app-token@v3`).
- Agno for the agent; agent-folder-architect for the guide; project-context-architect for the
  scope.

**Spec:** `docs/superpowers/specs/2026-12-13-repository-and-pipeline-design.md`

## Global Constraints

- **Agentic IDP premise (owner, 2026-12-13).**
  - No portal, form or template catalog with inputs: everything the request carries comes from
    the conversation.
  - The agent chooses the template by reading it (`read_template`).
  - The automation has no UI and no inputs besides the merged file.
  - The only human step is the approval on GitHub.
- **One write:** the agent never calls the GitHub API to create anything. `read_template` and its
  token are read-only (Contents and Metadata read).
- **Kind:** `apiVersion: adap.io/v1alpha1`, `kind: RepositoryRequest`. `spec.template` matches
  `^[a-z][a-z0-9-]{1,30}$`. `spec.description` is a string of 1 to 350 characters. No other spec
  field, so no unknown field passes.
- **Paths:**
  - a request goes to `requests/repositories/<namespace>/<name>.yaml`;
  - every other kind keeps `instances/<namespace>/<group>/<kind>-<name>.yaml`.
- **The repository it creates:**
  - It is always private (`private: true`).
  - Its organization is the GitOps repository's owner.
  - Its template is `<org>/<ADAP_TEMPLATE_PREFIX><template>`, with a default prefix of
    `template-`.
  - The team's GitHub slug is `<ADAP_TEAM_PREFIX><namespace>`, with a default prefix of `""`.
  - Its topics are `adap` and `team-<namespace>`.
  - The team gets the `push` permission.
- **GitHub App permissions:**
  - Repository creation (organization): write
  - Administration (repository): write
  - Contents (repository): read
  - Members (organization): read
  - Metadata (repository): read
- **Where the App key lives:** in a GitHub Environment `adap-repositories` limited to the base
  branch.
- **AGENTS.md rules:**
  - English in the repo; generic names only (`my-org`, `example-app`).
  - Every commit has author and committer
    `iamalanabreu <317375711+iamalanabreu@users.noreply.github.com>`.
  - TDD; the smallest complete change.
  - Never edit `.projectmem/` by hand, except `plan.md`.
- **Before every push:**
  - the forbidden-names scan over outgoing commits must be 0;
  - no model identifier in commits or the PR.

## Review Focus

1. **A file whose path does not match its content.** For example, a request at
   `requests/repositories/sales/x.yaml` with `namespace: checkout`. `create.py` must refuse it
   without calling the API (Task 5).
2. **The same repository name requested by a second team.** The repository exists, but its topics
   say another team. The run must fail as a collision and give no team access (Task 5).
3. **A push that deletes or renames a request file.** Nothing is created, changed or deleted
   (Task 5, file selection).
4. **`read_template` asked for a repository that is not a template,** or one without the prefix.
   It returns an error listing the valid templates and never reads that repository (Task 4).
5. **A `spec.template` with capitals, spaces or a path,** such as `../x`. The guard refuses it
   before the PR (Task 1).

---

### Task 0: Branch, plan and spec status

**Files:**
- Create: `docs/superpowers/plans/2026-12-13-repository-and-pipeline.md` (this plan, from
  "# Repository and Pipeline Implementation Plan" down, without the pt-BR context)
- Modify: `docs/superpowers/specs/2026-12-13-repository-and-pipeline-design.md`

- [ ] **Step 1:** Create the branch `git checkout -b claude/repository-and-pipeline` from an
  up-to-date `main`. Check both identities with `git var`.
- [ ] **Step 2:** Save the plan. Set the spec's status to `approved (2026-12-13, owner)`.
- [ ] **Step 3:** Commit: `docs: plan for the repository and pipeline cycle`.

### Task 1: ADAP's own kind in the type index and the guard

**Files:**
- Create: `contracts/repository-request.schema.json`
- Modify: `adap/schemas.py`, `adap/guard.py`, `contracts/README.md`
- Test: `tests/test_guard.py`, `tests/test_contracts.py`

**Interfaces:**
- Produces:
  - `schemas.load_contract_kinds(root: Path = ROOT / "contracts") -> dict[tuple[str, str], Kind]`
    returns the files that carry `"x-adap-kind": {"apiVersion": ..., "kind": ...}`.
  - `schemas.index()` includes them even without the CRDs.
  - `guard.check()` returns the path `requests/repositories/<ns>/<name>.yaml` for
    `RepositoryRequest`.
  - `guard.allowed_group()` also accepts `adap.io`.

- [ ] **Step 1: Write the failing tests** in `tests/test_guard.py`:

```python
REPO = {"apiVersion": "adap.io/v1alpha1", "kind": "RepositoryRequest",
        "metadata": {"name": "orders-api", "namespace": "sales"},
        "spec": {"template": "domain-api", "description": "Orders API"}}

def test_a_repository_request_goes_outside_what_argo_cd_applies():
    assert list(guard.check([REPO])) == ["requests/repositories/sales/orders-api.yaml"]

@pytest.mark.parametrize("spec", [{"template": "Domain API", "description": "x"},
                                  {"template": "../x", "description": "x"},
                                  {"template": "domain-api", "description": "x", "visibility": "public"},
                                  {"template": "domain-api"}])
def test_a_repository_request_outside_the_contract_is_refused(spec):
    with pytest.raises(GuardError):
        guard.check([{**REPO, "spec": spec}])

def test_only_adaps_own_kinds_are_allowed_in_its_group():
    with pytest.raises(GuardError, match="unknown type"):
        guard.check([{**REPO, "kind": "Anything"}])

def test_adaps_kinds_are_known_without_the_crds():
    assert ("adap.io/v1alpha1", "RepositoryRequest") in schemas.load_contract_kinds()
```

  Also add a test in `tests/test_contracts.py`: the new schema passes
  `Draft202012Validator.check_schema`.
- [ ] **Step 2:** Run `pytest -q tests/test_guard.py tests/test_contracts.py`. Expected: the new
  tests FAIL.
- [ ] **Step 3:** Write the contract.
  - Shape: object, `additionalProperties: false`.
  - Properties: `apiVersion` const, `kind` const, `metadata` object, and `spec`.
  - `spec`: `additionalProperties: false`; requires `template` and `description`, with the values
    in Global Constraints.
  - Add an `x-adap-kind` key.
- [ ] **Step 4:** Implement `load_contract_kinds()`. Each Kind gets `plural` `kind.lower() + "s"`,
  `namespaced=True`, `schema` equal to the contract, and `description` equal to the contract's
  `description`.
  - Merge it in `index()` on both return paths.
  - In `guard.check`, choose the path by `(group, kind)`.
  - In `allowed_group`, add `group == "adap.io"`.
- [ ] **Step 5:** Run `pytest -q tests`. Expected: all pass, and the CEL policies do not refuse a
  `RepositoryRequest`. If one does, fix the policy's match by characteristic, not by kind.
- [ ] **Step 6:** Commit: `feat(guard): a repository request is one of ADAP's own kinds`.

### Task 2: The proposal and the pull request for a repository

**Files:**
- Modify: `contracts/proposal.schema.json`, `adap/gitops.py`
- Test: `tests/test_contracts.py`, `tests/test_gitops.py`

**Interfaces:**
- Consumes: Task 1's `REPO` shape.
- Produces:
  - `request.environment` is optional only when every manifest's kind is `RepositoryRequest`;
  - `gitops._has_standard()` is True for `RepositoryRequest`;
  - the PR body says who applies.

- [ ] **Step 1: Write the failing tests:**
  - `test_a_repository_alone_needs_no_environment`: a proposal with `[REPO]` and no environment
    validates.
  - `test_a_cloud_resource_still_needs_an_environment`: a storage manifest without an
    environment is refused.
  - `test_a_repository_request_has_the_organizations_standard`: a simulated `propose([REPO],
    ...)` has `labels == []`.
  - `test_the_pr_says_who_applies`: the body contains `"a repository request is carried out by
    the platform's automation"`, and an environment-less request renders without `environment
    \`None\``.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Contract: take `environment` out of `request.required` and add an `allOf`
  if/then. When `manifests.items.properties.kind.const == "RepositoryRequest"`, nothing more is
  required; otherwise `request` requires `environment`.
  - `_has_standard` also returns True for `RepositoryRequest`.
  - Body sentence: "Argo CD applies after the merge (a repository request is carried out by the
    platform's automation)."
  - The environment phrase appears only when an environment is given.
- [ ] **Step 4:** Run `pytest -q tests`. Expected: all pass.
- [ ] **Step 5:** Commit: `feat(gitops): a pull request can carry a repository request`.

### Task 3: The catalog lists repository requests

**Files:**
- Modify: `adap/inventory.py`
- Test: `tests/test_inventory.py`

**Interfaces:**
- Produces: `_instance(path)` also parses `requests/repositories/<team>/<name>.yaml` into
  `{"team", "group": "adap.io", "kind": "repositoryrequest", "name", "path"}`. Delivered entries
  and pending PR files both use it.

- [ ] **Step 1: Write the failing test** `test_repository_requests_are_in_the_catalog`. With the
  existing fake tree, add `requests/repositories/payments/orders-api.yaml`. Then
  `instances("payments", "repositoryrequest")["instances"][0]["name"] == "orders-api"`.
- [ ] **Step 2:** Run it. Expected: FAIL.
- [ ] **Step 3:** Add a second compiled pattern, `REQUEST`, and try it in `_instance`.
- [ ] **Step 4:** Run `pytest -q tests`. Expected: all pass.
- [ ] **Step 5:** Commit: `feat(inventory): the catalog lists repository requests`.

### Task 4: `read_template`, the read-only view of the organization's standard

**Files:**
- Create: `adap/templates.py`
- Create the generic simulation templates:
  - `platform/repositories/templates/domain-api/README.md`
  - `platform/repositories/templates/domain-api/.github/workflows/ci.yaml`
  - `platform/repositories/templates/domain-api/.github/workflows/cd.yaml`
  - the same three files for `worker`
- Modify: `adap/tools.py`, `example.env` (names only: `ADAP_TEMPLATE_ORG`,
  `ADAP_TEMPLATE_PREFIX`, `ADAP_TEMPLATE_TOKEN`)
- Test: `tests/test_templates.py`, `tests/test_agent.py` (`ADAP_TOOLS`),
  `tests/test_agent_tools.py` (tool set)

**Interfaces:**
- Produces:
  - `templates.listing(*, client: httpx.Client | None = None) -> dict` returns
    `{"simulated": bool, "templates": [{"name", "description"}]}`.
  - `templates.read(name: str, *, client=None) -> dict` returns
    `{"simulated", "name", "readme", "files": [str]}`. `files` has at most 300 entries.
    An unknown name raises `TemplateError`, listing the valid names.
  - `tools.read_template(name: str = "") -> str` returns JSON, with `{"error": ...}` on
    `TemplateError`.
  - Ten tools: `read_template` goes after `read_guide` in `READ_TOOLS`.
- GitHub calls, with `Authorization: Bearer $ADAP_TEMPLATE_TOKEN`:
  - `GET /orgs/{org}/repos?type=all&per_page=100`, keeping entries with `is_template` and the
    prefix;
  - `GET /repos/{org}/{repo}/readme` with `Accept: application/vnd.github.raw+json`;
  - `GET /repos/{org}/{repo}/git/trees/{default_branch}?recursive=1`, blobs only.
- My call: the simulation folder is `platform/repositories/templates/<kind>/`, with two generic
  kinds, `domain-api` and `worker`, instead of the spec's single `example-template/`. The
  repository-alone scenario asks for a worker.

- [ ] **Step 1: Write the failing tests** in `tests/test_templates.py`, with
  `httpx.MockTransport`:
  - `test_without_configuration_it_simulates_from_the_generic_templates`: the names are
    `["domain-api", "worker"]` and `simulated` is True.
  - `test_it_lists_only_template_repositories_with_the_prefix`: the org returns `template-worker`
    (template), `template-old` (not a template) and `orders-api` (a template without the prefix).
    The result is `["worker"]`.
  - `test_reading_a_template_gives_readme_and_paths`: the readme text and the file paths come
    back.
  - `test_a_name_that_is_not_a_template_is_refused_without_reading_it` (Review Focus 4): `read("old")`
    raises `TemplateError` with `"worker"` in the message, and no request goes to
    `/repos/my-org/template-old/...`.
  - `test_more_than_300_files_are_cut_with_a_warning`.
- [ ] **Step 2:** Run them. Expected: FAIL (ImportError).
- [ ] **Step 3:** Implement `adap/templates.py`, with no Agno import, then the tool. The tool's
  docstring says:
  - the text is the organization's example repository;
  - use it to say what the repository will contain and to choose `spec.template`;
  - it writes nothing.
- [ ] **Step 4:** Update the tool-set tests, then run `pytest -q tests` and
  `./scripts/validate.sh; echo exit=$?`. Expected: all pass, and `exit=0`.
- [ ] **Step 5:** Commit: `feat(tools): read the organization's template repositories`.

### Task 5: The automation that creates the repository after the merge

**Files:**
- Create: `platform/repositories/create.py`, `platform/repositories/workflow.yaml`,
  `platform/repositories/README.md`
- Test: `tests/test_repositories_automation.py`

**Interfaces:**
- Consumes: `contracts/repository-request.schema.json` (Task 1), through `adap.contracts.errors`.
- Produces, in `create.py`:
  - `changed(before: str, after: str, root: Path) -> list[Path]`: the files under
    `requests/repositories/` that are added or modified (`git diff --name-only --diff-filter=AM`).
    An all-zero `before` means every file.
  - `apply(path: Path, root: Path, org: str, client: httpx.Client, template_prefix: str =
    "template-", team_prefix: str = "") -> dict`: returns `{"path", "repository", "outcome":
    "created" | "completed" | "failed", "reason"}`.
  - `main() -> int`: reads `GITHUB_REPOSITORY_OWNER`, `ADAP_TEMPLATE_PREFIX`, `ADAP_TEAM_PREFIX`
    and `GH_TOKEN`, writes a table to `$GITHUB_STEP_SUMMARY`, and returns 1 when any outcome is
    `failed`.
- Order inside `apply`, so that nothing is written on a refusal:
  1. Validate the contract.
  2. The path must equal `requests/repositories/<namespace>/<name>.yaml`.
  3. `GET` the template: it must exist with `is_template`.
  4. `GET /orgs/{org}/teams/{slug}`: the team must exist.
  5. `GET /repos/{org}/{name}`:
     - 200 with both topics: PUT the team only → `completed`;
     - 200 without them: `failed`, collision;
     - 404: generate with `private: true`, PUT the topics, PUT the team → `created`.

- [ ] **Step 1: Write the failing tests,** with `httpx.MockTransport` recording every request:
  - `test_a_new_request_creates_a_private_repository_from_the_template`: the generate payload is
    `{"owner": "my-org", "name": "orders-api", "description": ..., "private": True}`; then the
    topics `["adap", "team-sales"]`; then the team PUT with `{"permission": "push"}`. The outcome
    is `created`.
  - `test_a_repository_adap_created_only_gets_its_team_access_completed`: no generate call, one
    team PUT, outcome `completed`.
  - `test_a_name_another_team_owns_fails_and_writes_nothing` (Review Focus 2).
  - `test_a_missing_template_fails_before_anything_is_created`.
  - `test_a_missing_team_fails_before_anything_is_created`.
  - `test_a_file_whose_path_does_not_match_its_content_is_refused_without_calls` (Review Focus 1).
  - `test_an_invalid_file_fails_with_its_path`.
  - `test_deleted_or_renamed_files_are_not_selected` (Review Focus 3): in a temporary git repo,
    commit one file, then add one, delete one and rename one. `changed()` returns only the added
    one; a renamed file counts as added at its new path.
  - `test_the_workflow_runs_only_after_a_merge_with_the_key_in_its_environment`: parse
    `workflow.yaml` and check:
    - `on.push.paths == ["requests/repositories/**"]` and `workflow_dispatch`;
    - the job's `environment: adap-repositories`;
    - `permissions: {contents: read}`;
    - the App key is read only as `secrets.ADAP_APP_PRIVATE_KEY`;
    - ADAP is checked out at `vars.ADAP_REF`, and a step fails unless it is a 40-hex SHA.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Implement `create.py`. Use `httpx` and the ADAP checkout's `adap.contracts`, so
  there is one contract.
- [ ] **Step 4:** Write `workflow.yaml`:
  - Check out the GitOps repository with `fetch-depth: 0`.
  - Check out ADAP at `${{ vars.ADAP_REF }}`.
  - Run `actions/create-github-app-token@v3` with `client-id: ${{ vars.ADAP_APP_CLIENT_ID }}`,
    `private-key: ${{ secrets.ADAP_APP_PRIVATE_KEY }}` and `owner: ${{ github.repository_owner }}`,
    plus `permission-administration: write`, `permission-contents: read`,
    `permission-members: read` and `permission-organization-administration` only if the
    permission tables require it. Check `server-to-server-permissions.json`; the repository
    creation permission is named there.
  - Install ADAP's requirements, then run `create.py`.
  - Pin actions by commit SHA. If `git ls-remote` of the action repositories is refused in this
    session, keep the major tag and record it in debt as not pinned.
  - Then write the README install steps:
    1. create the App with the permissions;
    2. install it on the organization;
    3. create the environment limited to the base branch;
    4. set the secret and the variables (`ADAP_APP_CLIENT_ID`, `ADAP_REF`,
       `ADAP_TEMPLATE_PREFIX`, `ADAP_TEAM_PREFIX`);
    5. set the Argo CD Application path to `instances/` only;
    6. add CODEOWNERS for `requests/repositories/<team>/`.
- [ ] **Step 5:** Run `pytest -q tests` and validate. Run `actionlint` if it installs (`pip` or a
  Go binary from github.com releases); otherwise note "not verified".
- [ ] **Step 6:** Commit: `feat(platform): the automation that creates a requested repository`.

### Task 6: The guide, the map, the core sentence and the scenarios

**Files:**
- Modify:
  - `plugins/.blueprints/new-service.json`, then regenerate `plugins/new-service/` with
    `architect.py evolve-plan` and `evolve-apply`;
  - `knowledge/ecosystem/delivery.yaml` and `knowledge/ecosystem/README.md`;
  - `agents/adap/instructions.md` (one sentence);
  - `evals/adap_real.py`.
- Test: `tests/test_ecosystem.py`, `tests/test_guides.py`, `tests/test_agent.py`

**Interfaces:**
- Consumes:
  - `read_template` (Task 4);
  - `RepositoryRequest` (Task 1).
- Produces two new `Scenario` fields:
  - `must_validate_kind: str = ""`, checked in the `validate_manifests` calls' arguments;
  - `only_kinds: set[str] = field(default_factory=set)`, which every manifest of an opened PR must
    be.

- [ ] **Step 1: Write the failing tests:**
  - `test_repositories_and_their_pipelines_are_delivered_by_adap`: `source-repository`,
    `ci-pipeline` and `cd-pipeline` have `delivery == "adap"`, with kinds
    `[{"group": "adap.io", "kind": "RepositoryRequest"}]`. `pipeline-identity` is still `not-yet`.
  - Make the existing `test_every_component_adap_delivers_is_made_of_types_it_can_propose` run
    without the CRDs for `adap.io` kinds.
  - `test_the_new_service_guide_adds_the_repository_to_the_same_proposal`: the guide contains
    `read_template` and `RepositoryRequest`, and its description contains `"repository"`.
  - `test_the_core_says_who_carries_out_a_repository_request`: `CORE` contains
    `"a repository request is carried out by the platform's automation"`.
- [ ] **Step 2:** Run them. Expected: FAIL.
- [ ] **Step 3:** Update the blueprint:
  - Description: "Use when someone asks for a new service, API, worker or repository, or for
    something that needs more than one component."
  - Steps: list the templates, read the one that fits, and add a `RepositoryRequest` to the same
    proposal.
  - Constraint: the GitHub environment's identity variables are set by hand for now.
  - Then run evolve-plan, check that the diff is only these, and run evolve-apply.
- [ ] **Step 4:** Update the map entries and the `why` of `pipeline-identity`. Update the core
  sentence.
- [ ] **Step 5:** Update the scenarios:
  - `new-service-needs-more-than-one-resource`: add `read_template` to `must_call` and set
    `must_validate_kind="RepositoryRequest"`.
  - New `repository-alone`, team `sales`:
    - turns: "I need a repository for a new worker of the sales team, called invoice-worker.",
      then "Confirmed, go ahead and open it.";
    - write: `["never", "must"]`;
    - `must_call={"read_template", "validate_manifests"}`;
    - `only_kinds={"RepositoryRequest"}`;
    - `must_not_call={"describe_kind"}`.
  - Judge the two new fields.
- [ ] **Step 6:** Run `pytest -q tests`. Check that the harness loads 14 scenarios. Expected: all
  pass.
- [ ] **Step 7:** Commit: `feat(agent): a new service brings its repository in the same proposal`.

### Task 7: Records and scope

**Files:**
- Create: `docs/adr/0012-repository-request-and-automation.md` (status `proposed`)
- Modify:
  - `docs/adr/0009-a-service-is-delivered-whole.md` (a pointer line);
  - `AGENTS.md`: the phase paragraph, the `platform/` row, and "How to extend": a new kind of
    repository is a template in the organization, not code;
  - `README.md`, `adap/README.md` (ten tools), `platform/README.md`, `contracts/README.md`;
  - `docs/debt.md`:
    - D04 is closed;
    - new entries for the identity variables of the GitHub environment, Day-2, internal
      visibility, actions not pinned by SHA (if they are not), and the first real organization;
  - `docs/e2e.md`: a section on installing the automation and the test-organization run;
  - `docs/context/adap/context.json`: scope and the map invariant now accepts ADAP's own kinds;
  - `.projectmem/plan.md`.

- [ ] **Step 1:** Write the records. Run `pytest -q tests/test_doc_links.py`. Expected: PASS.
- [ ] **Step 2:** Run `context.py adopt-plan`. Ask the owner to approve the digest
  (AskUserQuestion), then run `adopt-apply`. A different digest means asking again.
- [ ] **Step 3:** Run `make verify`. Expected: exit 0. Record with projectmem `add_decision`.
- [ ] **Step 4:** Commit: `docs: ADR-0012, the repository request and its automation`.

### Task 8: Proof and pull request

- [ ] **Step 1: Real-model runs** (write simulated, credential injected by the proxy), in the
  background:
  - `new-service-needs-more-than-one-resource` ×4 and `repository-alone` ×4. Bar: 4 of 4.
  - A full run. Bar: 14 of 14.
  - On failure: fix in the guide or the tool description first, and in the core only if the fix
    applies to every request. Log each failure with `log_issue`. A failure that also happens with
    `main`'s text is reported as variation.
- [ ] **Step 2: End to end.** It needs the owner's test organization, template and App. Without
  them it is reported as "not run" and the reason goes in `docs/e2e.md`.
- [ ] **Step 3:** Get one review of the whole branch from a fresh reviewer. Make one fix pass for
  Critical and Important findings, each with a failing test first.
- [ ] **Step 4:** Commit the graph refresh. Then:
  - run the leak scan on `origin/main..HEAD` (must be 0);
  - check identities;
  - `git push -u origin claude/repository-and-pipeline`;
  - open a DRAFT PR to `main` with the repository's template;
  - wait for CI.
- [ ] **Step 5:** Report in pt-BR: executed, verified, not tested, blocked, rulings, deferred
  minors. Stop: ADR-0012 and the merge are the owner's.

## Verification

- `make verify` exits 0, with the new tests from Tasks 1 to 6.
- Real model: 4 of 4 on both service scenarios, and 14 of 14 on the full run, or the real numbers
  with the failures named.
- The simulated PR for "repository alone" holds only
  `requests/repositories/sales/invoice-worker.yaml` and no `adap/no-standard` label.
- `create.py` tests cover the six outcomes and the three file-selection cases. The workflow's
  test checks its trigger, environment, permissions and pinned ADAP ref.
- CI is green on the draft PR; `git status` is clean and the branch is pushed.
