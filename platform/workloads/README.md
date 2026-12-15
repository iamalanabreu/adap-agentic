# platform/workloads/

What the platform's operator installs, once per environment cluster, so a `Workload` that ADAP proposes runs
there ([ADR-0013](../../docs/adr/0013-workload-golden-path.md)). The agent proposes a kro `Workload` instance. After the merge,
the hub's Argo CD syncs it to the environment's cluster. kro in that cluster then creates its
ServiceAccount, ConfigMap, Deployment and (with a port) Service with the security baseline fixed.

- **In:**
  - the Argo CD project and ApplicationSet for one environment (`applicationset.yaml`);
  - the ClusterRole kro needs (`kro-clusterrole.yaml`);
  - the steps below.
- **Out:**
  - installing Argo CD or the clusters;
  - the workload's Azure identity, ingress, autoscaling and automatic image updates (D21 in
    [docs/debt.md](../../docs/debt.md)).

## Where a workload lives

The guard writes each instance to `workloads/<environment>/<team>/<name>.yaml` in the GitOps
repository. The ApplicationSet makes one Application per team directory: `<team>-<environment>`,
in the namespace `<team>`, which it creates with the `restricted` Pod Security level. The project
syncs only `kro.run/Workload`, and never into a system namespace (`kube-system`, `kube-public`,
`kube-node-lease`, `argocd`, `kro-system`). A raw Deployment merged by hand into `workloads/` is
refused by Argo CD, not applied. When a team's last file goes, its directory goes, and the
ApplicationSet deletes that Application together with what it synced: Argo CD adds the resources
finalizer to generated Applications unless `preserveResourcesOnDeletion` is set.

## Install (once per environment cluster)

Prerequisites:
- `kubectl` and `helm` pointed at the environment cluster;
- the cluster registered in the hub's Argo CD under a name (the example uses `aks-example-dev`);
- this repository checked out at the commit you run.

1. **kro**, pinned, in aggregation mode, so kro only reconciles the types you grant:

   ```bash
   helm install kro oci://registry.k8s.io/kro/charts/kro --namespace kro-system --create-namespace --version=0.10.0 --set rbac.mode=aggregation
   ```

   ```bash
   kubectl apply -f platform/workloads/kro-clusterrole.yaml
   ```

2. **The golden path**, then check that it is `Active`:

   ```bash
   kubectl apply -f plugins/workload/assets/platform/rgd.yaml
   ```

   ```bash
   kubectl get resourcegraphdefinition workload
   ```

3. **The cluster rules and their bindings.** The workload baseline covers every Deployment,
   StatefulSet and DaemonSet, ADAP's or not. The image rule covers every `Workload`. Before
   binding, check that the workloads already running meet the baseline (step "Validate").

   ```bash
   kubectl apply -f platform/policies/
   ```

   ```bash
   .venv/bin/python -m adap.schemas && .venv/bin/python -m adap.bindings | kubectl apply --server-side -f -
   ```

4. **In the hub**, apply a copy of `applicationset.yaml` for this environment. Change `dev`, the
   cluster name, the GitOps repository URL and its branch.

## Validate

- **Before step 3:** list what the baseline would deny. Start with `Warn` instead of `Deny` in
  the bindings if anything existing fails, and fix it before switching to `Deny`.
- **After step 3, updates too:** the baseline judges every update of a Deployment, so one that
  does not meet it can no longer change. On a local API server (2026-12-15) re-applying kro
  v0.10.0's own manifest, unchanged, was denied ("every container needs a read-only root
  filesystem"), and so was a restart of Argo CD's `argocd-server`. Upgrade kro, and any system
  Deployment that does not meet the baseline, with the bindings on `Warn`; whether system
  namespaces leave the binding is open (debt D21).
- **Namespace created by the sync:** `CreateNamespace=true` needs `{group: "", kind: Namespace}`
  in the project's `clusterResourceWhitelist`, and the file has it: without it Argo CD refuses every
  sync with "resource :Namespace is not permitted in project workloads".
- **System namespaces:** the `!` destination rules cover namespaced objects (a Workload naming
  `kube-system` was refused with "namespace kube-system is not permitted in project 'workloads'"),
  but not a `Namespace` manifest, which names itself. So the project also denies the same system
  namespaces by name in `clusterResourceBlacklist`: a `Namespace` named `kube-system` merged by hand
  is refused with it, and without it was accepted and relabeled.
- **Not covered:** a `Namespace` manifest merged by hand under `workloads/<environment>/<team>/`
  that names any namespace not on the deny list (another team's, `default`, the namespace of your
  ASO controller or policy engine, or the team's own) is adopted by that team's Application: Argo CD
  creates the namespace or overwrites its labels, the Pod Security ones included. The Application
  has `prune: true`, so removing that file later, a revert included, would delete the namespace and
  everything in it (not run: inferred from how prune works). The pull request's human review is the
  gate. Add your cluster's own system namespaces to both lists of the project: the `!`
  destinations and `clusterResourceBlacklist` (a test keeps the two equal).
- **How this was checked:** against Argo CD v3.6.6 run locally as processes, not in a real cluster.
  The `name` field of `clusterResourceWhitelist` and `clusterResourceBlacklist` entries exists in the
  AppProject CRD of v3.6.6; on an older Argo CD, check that your version has it.
- **After a merge:** the Application `<team>-<environment>` is `Synced`, and
  `kubectl get workload -n <team>` is `ACTIVE`. Then run
  `kubectl get deploy,svc,sa,cm -n <team> -l managed-by=adap` and check that the objects are there.

## Rollback

- **One workload:** revert its file in the GitOps repository through a pull request. Argo CD
  prunes the instance, and kro deletes what it created.
- **The whole path:** delete the ApplicationSet in the hub first, so nothing is synced, then the
  RGD.
  - **Impact:** deleting the RGD removes the `Workload` CRD and, with it, every instance and its
    objects in that cluster.
  - **Ask first:** confirm with the owning teams before you do this.
