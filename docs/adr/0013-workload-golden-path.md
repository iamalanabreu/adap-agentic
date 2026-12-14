# ADR-0013: a service's workload is a kro golden path, expanded in its environment's cluster

- **Status:** proposed (2026-12-14)
- **Relates to:**
  - [ADR-0001](0001-free-inside-locked-at-output.md): one write;
  - [ADR-0002](0002-policy-lock-at-output.md): policy lock at the output;
  - [ADR-0006](0006-gitops-repo-is-the-catalog.md): the GitOps repository is the catalog;
  - [ADR-0007](0007-team-authorization.md): team authorization;
  - [ADR-0009](0009-a-service-is-delivered-whole.md): a service is delivered whole;
  - [ADR-0012](0012-repository-request-and-automation.md): a repository is a request.
- **Design:** [application in the cluster](../superpowers/specs/2026-12-14-application-in-cluster-design.md)

## Context

The map marked `service` and `worker` as `not-yet`, so the agent told teams to write their
Kubernetes manifests by hand. The map has Argo CD in a hub and one cluster per environment. kro
creates resources only in the cluster it runs in.

## Decision

1. **A golden path, not raw manifests.** The agent proposes a `kro.run/v1alpha1 Workload`:
   - **required:** team, environment and image;
   - **optional:** port, replicas, cpu, memory and non-secret config.

   `allowed_group` does not change: the agent never proposes a Deployment. The RGD
   (`plugins/workload/`) creates:
   - a ServiceAccount without a token;
   - a ConfigMap;
   - a Deployment;
   - with a port, a Service and TCP probes.
2. **The baseline is fixed and checked twice.** The RGD writes it, and the cluster rules require it
   of every apps Deployment, StatefulSet and DaemonSet, ADAP's or not, for its containers and init
   containers (a container's own setting wins over the pod's, as at runtime):
   - non-root;
   - read-only root filesystem (the RGD mounts an `emptyDir` at `/tmp`);
   - no privilege escalation;
   - every capability dropped and none added;
   - the RuntimeDefault seccomp profile;
   - cpu and memory requests and limits;
   - no host PID, network or IPC namespace and no host path volume.

   The team namespace is also created with the `restricted` Pod Security level.

   A rule by characteristic also requires any `spec.image` to name a version: not `latest`.
3. **kro runs in each environment cluster (decision A1).** The guard writes a workload to
   `workloads/<environment>/<team>/<name>.yaml`, outside `instances/`, which the hub applies. In
   the hub, an ApplicationSet per environment makes one Application per team directory. Its fixed
   project syncs only `Workload`.
4. **The Kubernetes namespace is the team (decision B).** It is the same name the authorization and
   the catalog use. The Application creates the namespace.
5. **A new version is the same file with another image.** The agent reads the current instance in
   the catalog and proposes it again. A human approves, as for anything else.
6. **No Azure identity for the workload yet (decision C).** Its client id exists only in the status
   of the ASO identity, in the hub, after it is created.
7. **The Kubernetes types are checked against their official OpenAPI** at a pinned version
   (`platform/kubernetes.lock.json`). These schemas are for tests and bindings only, not for
   proposals.

## Consequences

- `service` and `worker` are delivered by ADAP. `namespace` and `gitops-application` are set by the
  operator's ApplicationSet, not by the agent.
- Whoever operates the platform installs kro, the RGD, the rules and the ApplicationSet once per
  environment cluster (`platform/workloads/`). The baseline rule then also judges workloads that
  ADAP did not create.
- **Debt (D21):**
  - the workload identity;
  - automatic image updates, which would be a second writer;
  - autoscaling;
  - ingress;
  - Jobs and CronJobs under the baseline;
  - Argo CD into a real environment cluster.

## Alternatives

- **kro in the hub, emitting an Argo CD Application and a chart (A2).** One kro install, but a chart
  and an RGD to keep in step and a Helm path new to ADAP. Ruled out for this cycle.
- **The agent proposes raw Deployments.** That would open `allowed_group` to the core types and
  make the baseline the agent's choice instead of a fixed recipe.
- **The service's repository holds its manifests.** That puts the workload outside the catalog and
  outside the one reviewed pull request.
