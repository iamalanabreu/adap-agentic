# platform/

Platform rules that apply to everything ADAP proposes ([ADR-0002](../docs/adr/0002-policy-lock-at-output.md)).

- **In:** `crds.lock.json` (pinned version and sha256 of the Azure Service Operator CRDs used as schema), `kubernetes.lock.json` (the Kubernetes OpenAPI documents, pinned the same way, that the tests and bindings check pod templates against; the agent never proposes those types), `argocd.lock.json` (the pinned Argo CD API description the tests check the status fake against) and `policies/` (CEL rules in the `ValidatingAdmissionPolicy` format).
- **Out:** hand-written schema per resource, secrets, and code other than `repositories/`.
- **Workloads:** `workloads/` holds what the operator installs once per environment cluster so a `Workload` runs there: the kro ClusterRole and the Argo CD project and ApplicationSet ([README](workloads/README.md), [ADR-0013](../docs/adr/0013-workload-golden-path.md)).
- **Repositories:** `repositories/` holds the workflow and script that carry out a merged repository request in the GitOps repository, and the two generic templates the simulation reads ([README](repositories/README.md), [ADR-0012](../docs/adr/0012-repository-request-and-automation.md)).
- **Follow-up:** `follow-up/` holds what the operator sets so the agent can read a request's pull request, Argo CD state and readiness: a read-only Argo CD account and the two variables ([README](follow-up/README.md)).
- **By characteristic:** a policy with the annotation `adap.io/when-schema-has: spec.<field>` applies to every type whose schema has that field (tags, `publicNetworkAccess`, `disableLocalAuth`, `allowSharedKeyAccess`, TLS), so a type never requested before is covered too. A public endpoint needs `adap.io/public-network-exception` with the reason, which shows up in the PR.
- **How:** the write tool (`adap/guard.py`) evaluates these policies before opening the PR; whoever operates the platform installs the same files in the cluster, with the bindings from `python -m adap.bindings` (one Deny binding per policy, scoped like the guard), to block again at apply. Tested on a real API server: [docs/e2e.md](../docs/e2e.md). A new policy needs a passing case and a failing case in `tests/test_guard.py`.
- **CRDs:** `python -m adap.schemas` downloads and checks the lock's file into `~/.cache/adap` (or `ADAP_CRDS_CACHE`).
