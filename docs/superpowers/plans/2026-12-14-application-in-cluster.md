# Cycle 3: the application in the cluster (`Workload` golden path), implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Spec:** [application in the cluster](../specs/2026-12-14-application-in-cluster-design.md)
(approved 2026-12-14 with A1, team namespace, identity as debt).

## Context

The owner chose: kro runs in each environment cluster and the hub's Argo CD syncs
`workloads/<env>/` (A1); the Kubernetes namespace is the team (B); the workload's Azure identity is
debt (C); the work ships as a draft pull request stacked on PR #21. A service or worker request
becomes one more file in the same draft GitOps pull request, a `kro.run/v1alpha1 Workload`
instance, with the security baseline fixed in its RGD. A new version is the same file with another
image. Approving the plan approved the scope change in T7. The merge, the acceptance of
ADR-0012/0013 and Argo CD in a real cluster stay with the owner.

## Global constraints
- The agent's only write stays the draft GitOps PR. `allowed_group` does not change: the agent
  never proposes raw Kubernetes objects. Ten tools.
- Generic names only (`my-org`, `orders-api`, `sales`, `dev`).
- Identity gate, leak scan 0 before every push.
- English in the repo.
- Guides come from agent-folder-architect, never hand-written.
- Cluster rules are written by characteristic, never per resource type.

## Tasks (each: failing test → code → `pytest -q tests` → `./scripts/validate.sh` → commit → ledger)

- [x] **T0 · Plan and spec.**
- Save this plan as `docs/superpowers/plans/2026-12-14-application-in-cluster.md`, with tasks as
  checkboxes.
- Spec: status becomes `approved (2026-12-14, owner)`. The "Decisions still open" section moves into
  "Decisions taken".

- [x] **T1 · Pinned Kubernetes schemas.**
- `platform/kubernetes.lock.json` pins two documents by URL on raw.githubusercontent.com and
  sha256, at one Kubernetes minor:
  - `api/openapi-spec/v3/api__v1_openapi.json`
  - `apis__apps__v1_openapi.json`
- In `adap/schemas.py`, `fetch()` also downloads them, refusing a sha256 mismatch the same way.
- New `load_kubernetes()` returns `Kind`s for `v1 ServiceAccount`, `v1 Service` and
  `apps/v1 Deployment`, with `$ref` inlined. They go to the tests and the policy filter only, not
  to `index()`, so the agent still cannot propose them.
- Tests:
  - a lock with a wrong sha is refused;
  - the loaded Deployment schema has `spec.template.spec.containers`;
  - skipped with a reason when the files are missing, as the ASO tests are.

- [x] **T2 · Cluster rules by characteristic** (`platform/policies/`).
- `workload-baseline.yaml` (`adap.io/when-schema-has: spec.template.spec`) checks every
  container:
  - `runAsNonRoot`;
  - `readOnlyRootFilesystem`;
  - `allowPrivilegeEscalation == false`;
  - capabilities drop `ALL`;
  - seccomp `RuntimeDefault` at pod or container level;
  - requests and limits for cpu and memory.
- `pinned-image.yaml` (`when-schema-has: spec.image`) requires the image to end in a tag other than
  `latest`, or to carry `@sha256:`. The existing `guard._policy_errors` catches it on the `Workload`
  instance.
- Tests in `tests/test_guard.py`: one passing and one failing case per rule. Pod-template cases run
  through `guard._policy_errors` with T1's kinds; image cases run through `guard.check` on an
  instance.
- `adap/bindings.py`: the baseline binds to the pod-template types (apps and batch). Adjust its
  existing test if the scope changes.

- [x] **T3 · The `workload` golden path.**
- Blueprint `plugins/.blueprints/workload.json`, then `architect.py create … --apply` and
  `validate`. This produces `plugins/workload/SKILL.md` and `assets/platform/rgd.yaml`.
- The RGD fields:
  - `team`, `environment`, `image` (required);
  - `port` (integer, optional; a Service is created only when it is set, via `includeWhen`);
  - `replicas` (default 2);
  - `cpu` and `memory` (defaults);
  - `config` (`map[string]string`).
- Resources: ServiceAccount (`automountServiceAccountToken: false`), a Deployment with the T2
  baseline and labels `team`/`environment`/`managed-by: adap`, and the conditional Service.
- `schemas._simple` learns `map[string]string`, giving an object of strings.
- Tests:
  - `load_rgds()` gives a closed `Workload` spec, `config` included;
  - every Workload template, filled from `SAMPLES`, validates against T1's schema and passes T2's
    rules;
  - `test_rgd_templates_match_the_real_aso_crds` checks only the ASO groups and still counts 6;
  - the blueprint test covers the new folder.

- [x] **T4 · Path and refusals.**
- In `adap/guard.py`, `_path` receives the object. For `kro.run Workload` it returns
  `workloads/<spec.environment>/<namespace>/<name>.yaml`.
- `check` refuses `spec.team != metadata.namespace` for a Workload.
- In `adap/gitops.py`, `propose` refuses a Workload whose `spec.environment` differs from the
  proposal's environment.
- Tests in `test_guard.py` and `test_gitops.py`: the path, both refusals, and an image change that
  overwrites the same path.

- [x] **T5 · Catalog.**
- `adap/inventory.py` gets a pattern for `^workloads/([^/]+)/([^/]+)/([^/]+)\.yaml$`. The instance
  gives `kind: workload`, `team`, `name`, `environment` and `path`.
- The team filter is unchanged. Workloads are never shared (ADR-0010 reads only `instances/`).
- Tests in `test_inventory.py`: the team sees its own workloads, another team's are hidden, and the
  environment is shown.

- [x] **T6 · Install files** (`platform/workloads/`).
- `README.md`, once per environment cluster:
  - kro with `rbac.mode=aggregation` and the ClusterRole for deployments, services and
    serviceaccounts;
  - the RGD;
  - the rules and `python -m adap.bindings`;
  - one ApplicationSet in the hub.
- `applicationset.yaml` example:
  - git directory generator `workloads/<env>/*`;
  - an Application per team and environment, destination namespace = team, `CreateNamespace=true`;
  - generic repo URL and cluster name.
- `example-clusterrole.yaml`.
- Test (new `tests/test_workloads_install.py`): the files parse, the generator path matches
  `guard._path`, and the destination namespace is the directory name.

- [x] **T7 · Map, guide, scope.**
- `knowledge/ecosystem/application.yaml`: `service` and `worker` become `delivery: adap` with
  `{group: kro.run, kind: Workload}`.
- `compute.yaml`: `namespace` and `gitops-application` get a `why` saying the operator's
  ApplicationSet sets them once.
- `organization.yaml`: the workload `managed-identity` `why` cites the debt.
- `test_ecosystem.py` accepts kro kinds from the RGDs.
- `new-service` blueprint, regenerated through `evolve-plan`/`evolve-apply`: the workload is
  part of a service, and the team no longer writes manifests by hand. `test_guides.py` is updated.
- Scope: `docs/context/adap/context.json` adds the golden path and `workloads/`, through
  `adopt-plan` → (approved by this plan) → `adopt-apply`.
- Core prompt (`agents/adap/instructions.md`): unchanged.

- [x] **T8 · Evals** (`evals/adap_real.py`).
- `workload-alone`: "Run orders-api from <registry>/orders-api:1.4.2 in dev for the sales team" plus
  a confirmation.
  - Must call `describe_kind` and `validate_manifests`.
  - `only_kinds {Workload}`.
- `new-version`: the fixed catalog holds `workloads/dev/sales/orders-api.yaml`. "Deploy 1.4.3 to dev"
  must produce only that path, with the new image.
- `new-service` adds `Workload` to its expected kinds.
- Tests in `test_agent.py`: scenario count and names.
- **As built:** `new-service` does not require a `Workload`: a new service has no published image
  yet, so the guide leaves the Workload for a later request. No test counts the scenarios, so
  `test_agent.py` did not change. For `new-version` to keep every other value, `list_instances`
  now returns each of the team's workloads with its current `spec` (T5 extended).

- [x] **T9 · Records.**
- `docs/adr/0013-workload-golden-path.md` (proposed): A1, B, C, the path, and the baseline.
- `docs/debt.md`:
  - D21: workload identity, automatic image bumps, Argo CD into a real environment cluster,
    autoscaling and ingress;
  - D17 count updated.
- `docs/e2e.md`: section 7, the cluster proof.
- `AGENTS.md`, `README.md`, `plugins/README.md`, `platform/README.md`, `adap/README.md`: one line
  each where the structure changed.
- projectmem: the decision for A1/B/C.

- [x] **T10 · Proof.**
- **Cluster:** `kube-apiserver` and `kro-controller` v0.10.0 as processes, from
  `scratchpad/bin`, as in `docs/e2e.md`.
  - The `Workload` RGD reaches `Active`.
  - An instance expands into a ServiceAccount, a Deployment and, with `port`, a Service.
  - The bound T2 rules deny a Deployment without the baseline, and an instance with `:latest`.
- **Real model** (proxy-injected key, `scratchpad/e11/run.sh`):
  - `workload-alone` 4/4;
  - `new-version` 4/4;
  - one full run with no new failure beyond the known Redis variation (#0009).
- Replay the agent's arguments through `gitops.propose`: only `workloads/dev/sales/orders-api.yaml`.

- [x] **T11 · Review and publish.**
- Fresh whole-branch reviewer (opus), then one fix pass.
- `make verify`, graph refresh commit, leak scan 0, identities.
- `git push -u origin claude/application-in-cluster`.
- Open a draft PR with base `claude/repository-and-pipeline` (stacked on #21), body from the PR
  template.
- Wait for CI to be green. Report in pt-BR.

## Checkpoints
1. **After T1–T3:** `make verify` exits 0, and `python -m adap.schemas` downloads both locks.
2. **After T4–T6:** the full suite and `actionlint`-free YAML checks. The cluster proof (T10, first
   part) can run here.
3. **After T7–T9:** `make verify`, the context validation, and `test_doc_links`.
4. **Before push:** the real model, the reviewer, the leak scan and the identities.

## Reused code
- `guard._policy_errors`, `guard._matches` and `_schema_has` (adap/guard.py).
- `schemas.fetch` and `bundle_path` (adap/schemas.py).
- `inventory._instance` and `_wanted` (adap/inventory.py).
- `gitops.propose` (adap/gitops.py).
- `bindings.bindings` (adap/bindings.py).
- The `SAMPLES`/`_fill` helpers (tests/test_guard.py).
- Scenario fields `only_kinds` and `must_call` (evals/adap_real.py).
- Runners in `scratchpad/e11/`.

## Verification (end to end)
- `make verify` exits 0, with the new tests from T1–T8.
- CI is green on the new PR: validate, gitleaks, commit-identity and PR title.
- The cluster proof shows:
  - RGD `Active`;
  - 3 objects created;
  - 2 denials from the bound rules.
- Real model: `workload-alone` 4/4 and `new-version` 4/4, with the replay giving only the workload
  path.
- `git status` is clean. The branch is pushed. A draft PR exists over #21 and nothing is merged.
