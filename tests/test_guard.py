"""Output guard (ADR-0002): official schema, no unknown field, CEL policies and path."""

import copy
import re
from pathlib import Path
from typing import Any

import pytest
import yaml
from jsonschema import Draft4Validator

from adap import guard, schemas
from adap.guard import GuardError

CRD = """
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
spec:
  group: storage.azure.com
  scope: Namespaced
  names: {kind: StorageAccount, plural: storageaccounts}
  versions:
    - name: v20260601
      served: true
      schema:
        openAPIV3Schema:
          type: object
          properties:
            apiVersion: {type: string}
            kind: {type: string}
            metadata: {type: object}
            spec:
              type: object
              required: [owner]
              properties:
                location: {type: string}
                owner: {type: object, properties: {name: {type: string}}}
                allowBlobPublicAccess: {type: boolean}
                minimumTlsVersion: {type: string, enum: [TLS1_0, TLS1_2]}
                publicNetworkAccess: {type: string, enum: [Disabled, Enabled]}
                allowSharedKeyAccess: {type: boolean}
                tags: {type: object, additionalProperties: {type: string}}
            status: {type: object}
    - name: v20260601storage
      served: true
      schema: {openAPIV3Schema: {type: object}}
"""


@pytest.fixture
def kinds(tmp_path):
    path = tmp_path / "crds.yaml"
    path.write_text(CRD)
    return schemas.load_crds(path)


def storage(**spec):
    base = {
        "location": "brazilsouth",
        "owner": {"name": "rg"},
        "allowBlobPublicAccess": False,
        "minimumTlsVersion": "TLS1_2",
        "publicNetworkAccess": "Disabled",
        "allowSharedKeyAccess": False,
        "tags": {"team": "team-a", "environment": "dev"},
    }
    return {
        "apiVersion": "storage.azure.com/v20260601",
        "kind": "StorageAccount",
        "metadata": {"name": "data", "namespace": "team-a"},
        "spec": {**base, **spec},
    }


def test_crd_storage_version_is_skipped(kinds):
    assert set(kinds) == {("storage.azure.com/v20260601", "StorageAccount")}


def test_valid_manifest_becomes_a_file(kinds):
    files = guard.check([storage()], kinds)
    assert list(files) == ["instances/team-a/storage.azure.com/storageaccount-data.yaml"]
    assert yaml.safe_load(files["instances/team-a/storage.azure.com/storageaccount-data.yaml"])["spec"]["owner"]


@pytest.mark.parametrize(
    ("manifest", "error"),
    [
        (storage(location="westeurope"), "approved region"),
        (storage(allowBlobPublicAccess=True), "allowBlobPublicAccess"),
        (storage(minimumTlsVersion="TLS1_0"), "TLS 1.2"),
        (storage(publicNetworkAccess="Enabled"), "publicNetworkAccess must be Disabled"),
        (storage(allowSharedKeyAccess=True), "allowSharedKeyAccess must be false"),
        (storage(tags={"team": "team-a"}), "team and environment"),
        (storage(location="global", publicNetworkAccess="Enabled"), "publicNetworkAccess"),
        (storage(minimumTlsVersion="TLS9"), "is not one of"),
        (storage(locaton="brazilsouth"), "unknown field /spec/locaton"),
        ({**storage(), "spec": {"location": "brazilsouth"}}, "owner"),
        ({**storage(), "apiVersion": "v1", "kind": "Secret"}, "is not allowed"),
        ({**storage(), "kind": "Database"}, "unknown type"),
        ({**storage(), "metadata": {"name": "Data", "namespace": "team-a"}}, "DNS names"),
        ({**storage(), "metadata": {"name": "data"}}, "DNS names"),
        ({**storage(), "status": {}}, "no status"),
    ],
)
def test_refuses(kinds, manifest, error):
    with pytest.raises(GuardError, match=error):
        guard.check([manifest], kinds)


def test_refuses_empty_list_and_duplicates(kinds):
    with pytest.raises(GuardError, match="no manifests"):
        guard.check([], kinds)
    with pytest.raises(GuardError, match="duplicate"):
        guard.check([storage(), storage()], kinds)


def test_policy_with_missing_field_fails_closed(kinds):
    no_tls = storage()
    del no_tls["spec"]["minimumTlsVersion"]
    with pytest.raises(GuardError, match="TLS 1.2"):
        guard.check([no_tls], kinds)
    no_network = storage()
    del no_network["spec"]["publicNetworkAccess"]
    with pytest.raises(GuardError, match="publicNetworkAccess"):
        guard.check([no_network], kinds)


def test_global_location_is_accepted(kinds):
    assert guard.check([storage(location="global")], kinds)


def test_public_endpoint_needs_an_annotated_reason(kinds):
    public = storage(publicNetworkAccess="Enabled")
    reason = "public API consumed by partners over the internet"
    public["metadata"]["annotations"] = {"adap.io/public-network-exception": reason}
    assert guard.check([public], kinds)
    public["metadata"]["annotations"] = {"adap.io/public-network-exception": "because"}
    with pytest.raises(GuardError, match="publicNetworkAccess"):
        guard.check([public], kinds)


def test_characteristic_policies_skip_types_without_the_field(kinds):
    """A type with no publicNetworkAccess, tags or TLS field is not forced to have them."""
    bare = schemas.Kind("example.azure.com/v1", "Thing", "things", True, {"type": "object"}, "")
    thing = {"apiVersion": "example.azure.com/v1", "kind": "Thing", "metadata": {"name": "t", "namespace": "team-a"}}
    assert guard.check([thing], {("example.azure.com/v1", "Thing"): bare})


def test_repo_policies_are_validating_admission_policies():
    policies = guard.load_policies()
    assert policies
    for p in policies:
        assert p["kind"] == "ValidatingAdmissionPolicy" and p["spec"]["validations"]


def test_golden_paths_become_kro_types():
    kinds = schemas.load_rgds()
    aks = kinds[("kro.run/v1alpha1", "AksCluster")]
    instance: dict[str, Any] = {
        "apiVersion": "kro.run/v1alpha1",
        "kind": "AksCluster",
        "metadata": {"name": "payments", "namespace": "payments"},
        "spec": {
            "team": "payments",
            "environment": "hml",
            "location": "brazilsouth",
            "nodeCount": 2,
            "vmSize": "Standard_D4s_v5",
        },
    }
    assert guard.check([instance], {("kro.run/v1alpha1", "AksCluster"): aks})
    with pytest.raises(GuardError, match="unknown field"):
        guard.check([{**instance, "spec": {**instance["spec"], "extra": 1}}], {("kro.run/v1alpha1", "AksCluster"): aks})


SAMPLES = {
    "${schema.spec.nodeCount}": 2,
    "${schema.spec.location}": "brazilsouth",
    "${schema.spec.redundancy}": "Standard_LRS",
    "${schema.spec.vmSize}": "Standard_D4s_v5",
    "${schema.spec.sku}": "BasicV2",
    "${schema.spec.publisherEmail}": "apis@example.com",
    "${schema.spec.image}": "registry.example.com/orders-api:1.4.2",
    "${schema.spec.port}": 8080,
    "${schema.spec.replicas}": 2,
    "${schema.spec.cpu}": "250m",
    "${schema.spec.memory}": "256Mi",
    "${schema.spec.config}": {"LOG_LEVEL": "info"},
}


def _fill(value, key=""):
    """Replace kro expressions with sample values to check the template against the real CRD."""
    if isinstance(value, dict):
        return {k: _fill(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [_fill(v, key) for v in value]
    if isinstance(value, str) and "${" in value:
        return SAMPLES.get(value, re.sub(r"\$\{[^}]+\}", "example", value))
    return value


@pytest.mark.skipif(not schemas.bundle_path().exists(), reason="ASO CRDs not downloaded (python -m adap.schemas)")
def test_rgd_templates_match_the_real_aso_crds():
    kinds = schemas.index()
    checked = 0
    for rgd in sorted((schemas.ROOT / "plugins").glob("*/assets/platform/rgd.yaml")):
        for resource in yaml.safe_load(rgd.read_text())["spec"]["resources"]:
            if not resource["template"]["apiVersion"].split("/")[0].endswith(".azure.com"):
                continue  # the workload golden path creates Kubernetes types, checked below
            obj = _fill(resource["template"])
            obj["metadata"]["namespace"] = "example"
            guard.check([obj], kinds)
            checked += 1
    assert checked == 6


def test_plugins_match_their_agent_folder_architect_blueprint():
    import json
    import subprocess
    import sys

    architect = schemas.ROOT / ".agents/skills/agent-folder-architect/scripts/architect.py"
    plugins = schemas.ROOT / "plugins"
    blueprints = sorted((plugins / ".blueprints").glob("*.json"))
    # Every folder with a guide has a blueprint, golden path or not; every RGD belongs to one of them.
    folders = {p.parent.name for p in plugins.glob("*/SKILL.md")}
    assert {b.stem for b in blueprints} == folders
    assert {p.parents[2].name for p in plugins.glob("*/assets/platform/rgd.yaml")} <= folders
    assert "new-service" in folders - {p.parents[2].name for p in plugins.glob("*/assets/platform/rgd.yaml")}
    for blueprint in blueprints:
        folder = schemas.ROOT / "plugins" / blueprint.stem
        cmd = [sys.executable, str(architect), "validate", "--spec", str(blueprint), "--folder", str(folder)]
        out = subprocess.run([*cmd, "--layout", "hermes"], capture_output=True, text=True, check=False)
        assert json.loads(out.stdout)["ok"], out.stdout


@pytest.mark.skipif(not schemas.bundle_path().exists(), reason="ASO CRDs not downloaded (python -m adap.schemas)")
def test_private_storage_passes_and_a_public_one_does_not():
    """The private storage simulation: storage, private endpoint, private DNS zone (global) and its links."""
    manifests = list(yaml.safe_load_all((Path(__file__).parent / "fixtures" / "private-storage.yaml").read_text()))
    assert len(guard.check(manifests)) == 6
    public = copy.deepcopy(manifests)
    public[1]["spec"]["publicNetworkAccess"] = "Enabled"
    with pytest.raises(GuardError, match="publicNetworkAccess"):
        guard.check(public)


REPO = {
    "apiVersion": "adap.io/v1alpha1",
    "kind": "RepositoryRequest",
    "metadata": {"name": "orders-api", "namespace": "sales"},
    "spec": {"template": "domain-api", "description": "Orders API"},
}


def test_a_repository_request_goes_outside_what_argo_cd_applies():
    assert list(guard.check([REPO])) == ["requests/repositories/sales/orders-api.yaml"]


@pytest.mark.parametrize(
    "spec",
    [
        {"template": "Domain API", "description": "x"},
        {"template": "../x", "description": "x"},
        {"template": "domain-api", "description": "x", "visibility": "public"},
        {"template": "domain-api"},
        {"template": "domain-api", "description": ""},
        {"template": "domain-api", "description": "x" * 351},
        {"template": "domain-api\n", "description": "x"},
    ],
)
def test_a_repository_request_outside_the_contract_is_refused(spec):
    with pytest.raises(GuardError):
        guard.check([{**REPO, "spec": spec}])


def test_only_adaps_own_kinds_are_allowed_in_its_group():
    with pytest.raises(GuardError, match="unknown type"):
        guard.check([{**REPO, "kind": "Anything"}])


def test_adaps_kinds_are_known_without_the_crds():
    kind = schemas.load_contract_kinds()[("adap.io/v1alpha1", "RepositoryRequest")]
    assert kind.namespaced and kind.plural == "repositoryrequests"


def test_a_name_with_a_trailing_newline_is_refused():
    """Python's $ matches before a final newline: the file would land at a path the automation never reads."""
    with pytest.raises(GuardError, match="DNS names"):
        guard.check([{**REPO, "metadata": {"name": "orders-api\n", "namespace": "sales"}}])


KUBERNETES_DOWNLOADED = schemas.kubernetes_dir().exists()


def deployment(container: dict[str, Any] | None = None, pod: dict[str, Any] | None = None) -> dict[str, Any]:
    """A Deployment that meets the workload baseline; `container` and `pod` override its parts."""
    base = {
        "name": "app",
        "image": "registry.example.com/orders-api:1.4.2",
        "securityContext": {
            "runAsNonRoot": True,
            "readOnlyRootFilesystem": True,
            "allowPrivilegeEscalation": False,
            "capabilities": {"drop": ["ALL"]},
        },
        "resources": {"requests": {"cpu": "100m", "memory": "128Mi"}, "limits": {"cpu": "500m", "memory": "128Mi"}},
    }
    spec = {
        "securityContext": {"seccompProfile": {"type": "RuntimeDefault"}},
        "containers": [{**base, **(container or {})}],
    }
    return {
        "apiVersion": "apps/v1",
        "kind": "Deployment",
        "metadata": {"name": "orders-api", "namespace": "sales"},
        "spec": {
            "selector": {"matchLabels": {"app": "orders-api"}},
            "template": {"metadata": {"labels": {"app": "orders-api"}}, "spec": {**spec, **(pod or {})}},
        },
    }


@pytest.mark.skipif(not KUBERNETES_DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
def test_a_deployment_with_the_workload_baseline_passes_the_cluster_rules():
    kind = schemas.load_kubernetes()[("apps/v1", "Deployment")]
    assert guard._policy_errors(deployment(), kind, guard.load_policies()) == []


WEAK = {
    "root allowed": {
        "securityContext": {
            **deployment()["spec"]["template"]["spec"]["containers"][0]["securityContext"],
            "runAsNonRoot": False,
        }
    },
    "writable root": {
        "securityContext": {"runAsNonRoot": True, "allowPrivilegeEscalation": False, "capabilities": {"drop": ["ALL"]}}
    },
    "escalation": {
        "securityContext": {"runAsNonRoot": True, "readOnlyRootFilesystem": True, "capabilities": {"drop": ["ALL"]}}
    },
    "capabilities kept": {
        "securityContext": {"runAsNonRoot": True, "readOnlyRootFilesystem": True, "allowPrivilegeEscalation": False}
    },
    "no limits": {"resources": {"requests": {"cpu": "100m", "memory": "128Mi"}}},
    "capability added back": {
        "securityContext": {
            **deployment()["spec"]["template"]["spec"]["containers"][0]["securityContext"],
            "capabilities": {"drop": ["ALL"], "add": ["SYS_ADMIN"]},
        }
    },
    "container seccomp unconfined": {
        "securityContext": {
            **deployment()["spec"]["template"]["spec"]["containers"][0]["securityContext"],
            "seccompProfile": {"type": "Unconfined"},
        }
    },
}
# Pod-level ways around the container rules (the code review found each passing).
WEAK_POD: dict[str, dict[str, Any]] = {
    "host pid": {"hostPID": True},
    "host network": {"hostNetwork": True},
    "host ipc": {"hostIPC": True},
    "host path": {"volumes": [{"name": "root", "hostPath": {"path": "/"}}]},
    "root init container": {"initContainers": [{"name": "init", "image": "registry.example.com/init:1.0.0"}]},
}


@pytest.mark.skipif(not KUBERNETES_DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
@pytest.mark.parametrize("weak", list(WEAK))
def test_a_container_below_the_workload_baseline_is_denied(weak):
    kind = schemas.load_kubernetes()[("apps/v1", "Deployment")]
    errors = guard._policy_errors(deployment(WEAK[weak]), kind, guard.load_policies())
    assert errors and all("adap-workload-baseline" in e for e in errors)


@pytest.mark.skipif(not KUBERNETES_DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
@pytest.mark.parametrize("weak", list(WEAK_POD))
def test_a_pod_around_the_workload_baseline_is_denied(weak):
    kind = schemas.load_kubernetes()[("apps/v1", "Deployment")]
    errors = guard._policy_errors(deployment(pod=WEAK_POD[weak]), kind, guard.load_policies())
    assert errors and all("adap-workload-baseline" in e for e in errors)


@pytest.mark.skipif(not KUBERNETES_DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
def test_a_container_setting_wins_over_the_pod_one():
    """At runtime the container's securityContext overrides the pod's: root in the container is root."""
    kind = schemas.load_kubernetes()[("apps/v1", "Deployment")]
    root = {"securityContext": {**WEAK["root allowed"]["securityContext"]}}
    assert guard._policy_errors(
        deployment(root, pod={"securityContext": {"runAsNonRoot": True}}), kind, guard.load_policies()
    )
    pod_level = {"securityContext": {k: v for k, v in root["securityContext"].items() if k != "runAsNonRoot"}}
    pod = {"securityContext": {"runAsNonRoot": True, "seccompProfile": {"type": "RuntimeDefault"}}}
    assert guard._policy_errors(deployment(pod_level, pod=pod), kind, guard.load_policies()) == []


@pytest.mark.skipif(not KUBERNETES_DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
def test_a_pod_without_the_default_seccomp_profile_is_denied():
    kind = schemas.load_kubernetes()[("apps/v1", "Deployment")]
    assert guard._policy_errors(deployment(pod={"securityContext": {}}), kind, guard.load_policies())
    seccomp = {
        "securityContext": {
            **WEAK["root allowed"]["securityContext"],
            "runAsNonRoot": True,
            "seccompProfile": {"type": "RuntimeDefault"},
        }
    }
    assert guard._policy_errors(deployment(seccomp, pod={"securityContext": {}}), kind, guard.load_policies()) == []


IMAGE_KIND = schemas.Kind(
    "example.kro.run/v1",
    "App",
    "apps",
    True,
    {"type": "object", "properties": {"spec": {"type": "object", "properties": {"image": {"type": "string"}}}}},
    "",
)


@pytest.mark.parametrize(
    ("image", "ok"),
    [
        ("registry.example.com/orders-api:1.4.2", True),
        ("registry.example.com/orders-api@sha256:" + "a" * 64, True),
        ("registry.example.com:5000/orders-api:1.4.2", True),
        ("registry.example.com/orders-api:latest", False),
        ("registry.example.com/orders-api", False),
        ("registry.example.com:5000/orders-api", False),
    ],
)
def test_an_image_names_a_version(image, ok):
    app = {"apiVersion": "example.kro.run/v1", "kind": "App", "metadata": {"name": "a", "namespace": "sales"}}
    errors = guard._policy_errors({**app, "spec": {"image": image}}, IMAGE_KIND, guard.load_policies())
    assert (errors == []) is ok
    assert ok or "adap-pinned-image" in errors[0]


WORKLOAD_RGD = schemas.ROOT / "plugins" / "workload" / "assets" / "platform" / "rgd.yaml"


def workload(**spec: Any) -> dict[str, Any]:
    base = {"team": "sales", "environment": "dev", "image": "registry.example.com/orders-api:1.4.2"}
    return {
        "apiVersion": "kro.run/v1alpha1",
        "kind": "Workload",
        "metadata": {"name": "orders-api", "namespace": "sales"},
        "spec": {**base, **spec},
    }


def test_the_workload_golden_path_is_a_closed_kro_type():
    kinds = schemas.load_rgds()
    spec = kinds[("kro.run/v1alpha1", "Workload")].schema["properties"]["spec"]
    assert spec["required"] == ["team", "environment", "image"]
    assert spec["properties"]["config"] == {"type": "object", "additionalProperties": {"type": "string"}}
    assert spec["properties"]["port"] == {"type": "integer", "minimum": 0, "maximum": 65535}
    assert spec["properties"]["replicas"] == {"type": "integer", "minimum": 1}
    assert guard.check([workload(port=8080, config={"LOG_LEVEL": "info"})], kinds)
    for bad, error in [
        (workload(config={"RETRIES": 3}), "config"),
        (workload(debug=True), "unknown field"),
        (workload(image="registry.example.com/orders-api:latest"), "adap-pinned-image"),
    ]:
        with pytest.raises(GuardError, match=error):
            guard.check([bad], kinds)


@pytest.mark.skipif(not KUBERNETES_DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
def test_the_workload_templates_match_kubernetes_and_the_baseline():
    """Every object the golden path creates is valid for the API server and passes the cluster rules."""
    kubernetes, policies = schemas.load_kubernetes(), guard.load_policies()
    created = []
    for resource in yaml.safe_load(WORKLOAD_RGD.read_text())["spec"]["resources"]:
        obj = _fill(resource["template"])
        kind = kubernetes[(obj["apiVersion"], obj["kind"])]
        errors = [f"{'/'.join(map(str, e.path))}: {e.message}" for e in Draft4Validator(kind.schema).iter_errors(obj)]
        errors += guard.unknown_fields(obj, kind.schema) + guard._policy_errors(obj, kind, policies)
        assert errors == [], (resource["id"], errors)
        created.append(obj["kind"])
    assert sorted(created) == ["ConfigMap", "Deployment", "Deployment", "Service", "ServiceAccount"]


def test_a_workload_goes_to_its_environment_and_team_outside_instances():
    files = guard.check([workload()], schemas.load_rgds())
    assert list(files) == ["workloads/dev/sales/orders-api.yaml"]
    newer = guard.check([workload(image="registry.example.com/orders-api:1.4.3")], schemas.load_rgds())
    assert list(newer) == list(files) and "1.4.3" in newer["workloads/dev/sales/orders-api.yaml"]


@pytest.mark.parametrize("environment", ["../prd", "Dev", "dev/x", ""])
def test_a_workload_environment_must_be_a_name(environment):
    with pytest.raises(GuardError, match="environment"):
        guard.check([workload(environment=environment)], schemas.load_rgds())


def test_a_golden_path_instance_must_belong_to_its_namespace():
    with pytest.raises(GuardError, match="spec.team"):
        guard.check([workload(team="checkout")], schemas.load_rgds())


@pytest.mark.parametrize(
    "bad",
    [{"port": -1}, {"port": 70000}, {"replicas": 0}, {"replicas": -3}],
)
def test_workload_numbers_stay_in_range(bad):
    """port -1 matched neither the service nor the worker branch: kro created no Deployment and said nothing."""
    with pytest.raises(GuardError, match="minimum|maximum"):
        guard.check([workload(**bad)], schemas.load_rgds())


def test_a_workload_name_starts_with_a_letter():
    """Its Service is named after it, and a Service name is a DNS-1035 label."""
    late = workload()
    late["metadata"]["name"] = "1orders"
    with pytest.raises(GuardError, match="letter"):
        guard.check([late], schemas.load_rgds())


@pytest.mark.skipif(not KUBERNETES_DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
def test_every_workload_deployment_has_a_writable_tmp():
    """The root filesystem is read-only, so most runtimes need an emptyDir at /tmp."""
    for resource in yaml.safe_load(WORKLOAD_RGD.read_text())["spec"]["resources"]:
        if resource["template"]["kind"] != "Deployment":
            continue
        pod = resource["template"]["spec"]["template"]["spec"]
        assert {"name": "tmp", "emptyDir": {}} in pod["volumes"], resource["id"]
        assert {"name": "tmp", "mountPath": "/tmp"} in pod["containers"][0]["volumeMounts"], resource["id"]


def test_every_optional_workload_field_has_a_default():
    """kro cannot resolve ${schema.spec.x} for a field the instance left out and that has no default:
    a worker without config stayed IN_PROGRESS in a real kro v0.10.0 (docs/e2e.md section 7)."""
    fields = yaml.safe_load(WORKLOAD_RGD.read_text())["spec"]["schema"]["spec"]
    assert all("required=true" in str(v) or "default=" in str(v) for v in fields.values()), fields


RGDS = sorted((schemas.ROOT / "plugins").glob("*/assets/platform/rgd.yaml"))


def _slug(path: Path) -> str:
    return path.parent.parent.parent.name


@pytest.mark.parametrize("path", RGDS, ids=_slug)
def test_every_resource_that_reports_readiness_waits_for_it(path):
    for resource in yaml.safe_load(path.read_text())["spec"]["resources"]:
        template = resource["template"]
        reports = template["apiVersion"].split("/")[0].endswith(".azure.com") or template["kind"] == "Deployment"
        assert bool(resource.get("readyWhen")) == reports, resource["id"]


def test_a_new_version_of_a_workload_is_ready_only_once_rolled_out():
    """availableReplicas alone stays true while old pods serve a new image that never starts (kro run of
    2026-12-14): the Deployment controller must have seen the new generation, and every replica runs it."""
    for resource in yaml.safe_load(WORKLOAD_RGD.read_text())["spec"]["resources"]:
        if resource["template"]["kind"] != "Deployment":
            continue
        i = resource["id"]
        assert resource["readyWhen"] == [
            f"${{{i}.status.observedGeneration == {i}.metadata.generation}}",
            f"${{{i}.status.updatedReplicas == {i}.spec.replicas}}",
            f"${{{i}.status.availableReplicas == {i}.spec.replicas}}",
        ], i


@pytest.mark.parametrize("path", [p for p in RGDS if _slug(p) != "workload"], ids=_slug)
def test_an_azure_golden_path_carries_the_conditions_of_what_it_creates(path):
    rgd = yaml.safe_load(path.read_text())["spec"]
    azure = [r["id"] for r in rgd["resources"]]
    assert rgd["schema"]["status"] == {i: f"${{{i}.status.conditions}}" for i in azure}
