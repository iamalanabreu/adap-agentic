"""What whoever operates the platform installs once per environment cluster for workloads (ADR-0013)."""

import fnmatch
from pathlib import PurePosixPath

import yaml

from adap import guard, schemas

HERE = schemas.ROOT / "platform" / "workloads"
RGD = schemas.ROOT / "plugins" / "workload" / "assets" / "platform" / "rgd.yaml"


def docs(name: str) -> dict[str, dict]:
    return {d["kind"]: d for d in yaml.safe_load_all((HERE / name).read_text()) if d}


def test_the_applicationset_makes_one_application_per_team_from_the_path_the_guard_writes():
    found = docs("applicationset.yaml")
    appset = found["ApplicationSet"]["spec"]
    pattern = appset["generators"][0]["git"]["directories"][0]["path"]
    written = guard._path("kro.run/v1alpha1", "Workload", "sales", "orders-api", {"environment": "dev"})
    assert fnmatch.fnmatch(str(PurePosixPath(written).parent), pattern) and pattern == "workloads/dev/*"
    template = appset["template"]["spec"]
    assert template["destination"]["namespace"] == "{{.path.basename}}"
    assert template["source"]["path"] == "{{.path.path}}"
    assert "CreateNamespace=true" in template["syncPolicy"]["syncOptions"]
    # A templated project would let a directory name pick its permissions (Argo CD's own warning).
    assert template["project"] == found["AppProject"]["metadata"]["name"]


def test_the_namespace_is_created_with_the_restricted_pod_security_level():
    template = docs("applicationset.yaml")["ApplicationSet"]["spec"]["template"]["spec"]
    labels = template["syncPolicy"]["managedNamespaceMetadata"]["labels"]
    assert labels["pod-security.kubernetes.io/enforce"] == "restricted"


def test_the_project_never_syncs_into_a_system_namespace():
    """A manifest names its own metadata.namespace; the project's deny rules keep it out of these."""
    destinations = docs("applicationset.yaml")["AppProject"]["spec"]["destinations"]
    denied = {d["namespace"] for d in destinations if d["namespace"].startswith("!")}
    assert {"!kube-system", "!kube-public", "!kube-node-lease", "!argocd", "!kro-system"} <= denied


def test_the_project_syncs_only_workload_instances():
    project = docs("applicationset.yaml")["AppProject"]["spec"]
    assert project["namespaceResourceWhitelist"] == [{"group": "kro.run", "kind": "Workload"}]
    assert project["clusterResourceWhitelist"] == [{"group": "", "kind": "Namespace"}]
    assert project["sourceRepos"] and all("my-org" in r for r in project["sourceRepos"])


def test_the_kro_cluster_role_covers_everything_the_rgd_creates():
    role = docs("kro-clusterrole.yaml")["ClusterRole"]
    assert role["metadata"]["labels"] == {"rbac.kro.run/aggregate-to-controller": "true"}
    granted = {(g, r) for rule in role["rules"] for g in rule["apiGroups"] for r in rule["resources"]}
    plurals = {
        "ServiceAccount": "serviceaccounts",
        "ConfigMap": "configmaps",
        "Service": "services",
        "Deployment": "deployments",
    }
    for resource in yaml.safe_load(RGD.read_text())["spec"]["resources"]:
        template = resource["template"]
        group = template["apiVersion"].rpartition("/")[0]
        assert (group, plurals[template["kind"]]) in granted, template["kind"]
    assert {("kro.run", "workloads"), ("kro.run", "workloads/status")} <= granted


def test_a_namespace_manifest_cannot_name_a_system_namespace():
    """A Namespace names itself, so the `!` destinations do not see it: the same names are denied by name."""
    project = docs("applicationset.yaml")["AppProject"]["spec"]
    denied = {d["namespace"].removeprefix("!") for d in project["destinations"] if d["namespace"].startswith("!")}
    blacklist = project["clusterResourceBlacklist"]
    assert all(set(e) == {"group", "kind", "name"} and e["group"] == "" and e["kind"] == "Namespace" for e in blacklist)
    assert {e["name"] for e in blacklist} == denied
