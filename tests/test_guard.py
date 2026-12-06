"""Output guard (ADR-0002): official schema, no unknown field, CEL policies and path."""

import re
from typing import Any

import pytest
import yaml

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
        (storage(minimumTlsVersion="TLS1_0"), "TLS1_2"),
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
    with pytest.raises(GuardError, match="TLS1_2"):
        guard.check([no_tls], kinds)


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
    blueprints = sorted((schemas.ROOT / "plugins/.blueprints").glob("*.json"))
    assert len(blueprints) == len(schemas.load_rgds())
    for blueprint in blueprints:
        folder = schemas.ROOT / "plugins" / blueprint.stem
        cmd = [sys.executable, str(architect), "validate", "--spec", str(blueprint), "--folder", str(folder)]
        out = subprocess.run([*cmd, "--layout", "hermes"], capture_output=True, text=True, check=False)
        assert json.loads(out.stdout)["ok"], out.stdout
