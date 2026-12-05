"""Trava na saída (ADR-0002): schema oficial, sem campo desconhecido, políticas CEL e caminho."""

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
        "metadata": {"name": "dados", "namespace": "time-a"},
        "spec": {**base, **spec},
    }


def test_versao_storage_do_crd_nao_entra(kinds):
    assert set(kinds) == {("storage.azure.com/v20260601", "StorageAccount")}


def test_manifesto_valido_vira_arquivo(kinds):
    files = guard.check([storage()], kinds)
    assert list(files) == ["instances/time-a/storage.azure.com/storageaccount-dados.yaml"]
    assert yaml.safe_load(files["instances/time-a/storage.azure.com/storageaccount-dados.yaml"])["spec"]["owner"]


@pytest.mark.parametrize(
    ("manifesto", "erro"),
    [
        (storage(location="westeurope"), "região aprovada"),
        (storage(allowBlobPublicAccess=True), "allowBlobPublicAccess"),
        (storage(minimumTlsVersion="TLS1_0"), "TLS1_2"),
        (storage(minimumTlsVersion="TLS9"), "is not one of"),
        (storage(locaton="brazilsouth"), "campo desconhecido /spec/locaton"),
        ({**storage(), "spec": {"location": "brazilsouth"}}, "owner"),
        ({**storage(), "apiVersion": "v1", "kind": "Secret"}, "fora do permitido"),
        ({**storage(), "kind": "Database"}, "tipo desconhecido"),
        ({**storage(), "metadata": {"name": "Dados", "namespace": "time-a"}}, "nomes DNS"),
        ({**storage(), "metadata": {"name": "dados"}}, "nomes DNS"),
        ({**storage(), "status": {}}, "nada de status"),
    ],
)
def test_recusa(kinds, manifesto, erro):
    with pytest.raises(GuardError, match=erro):
        guard.check([manifesto], kinds)


def test_recusa_lista_vazia_e_repetido(kinds):
    with pytest.raises(GuardError, match="nenhum"):
        guard.check([], kinds)
    with pytest.raises(GuardError, match="repetido"):
        guard.check([storage(), storage()], kinds)


def test_politica_com_campo_ausente_falha_fechada(kinds):
    sem_tls = storage()
    del sem_tls["spec"]["minimumTlsVersion"]
    with pytest.raises(GuardError, match="TLS1_2"):
        guard.check([sem_tls], kinds)


def test_politicas_do_repo_sao_validating_admission_policy():
    policies = guard.load_policies()
    assert policies
    for p in policies:
        assert p["kind"] == "ValidatingAdmissionPolicy" and p["spec"]["validations"]


def test_caminhos_dourados_viram_tipos_kro():
    kinds = schemas.load_rgds()
    aks = kinds[("kro.run/v1alpha1", "AksCluster")]
    instance: dict[str, Any] = {
        "apiVersion": "kro.run/v1alpha1",
        "kind": "AksCluster",
        "metadata": {"name": "pagamentos", "namespace": "pagamentos"},
        "spec": {
            "team": "pagamentos",
            "environment": "hml",
            "location": "brazilsouth",
            "nodeCount": 2,
            "vmSize": "Standard_D4s_v5",
        },
    }
    assert guard.check([instance], {("kro.run/v1alpha1", "AksCluster"): aks})
    with pytest.raises(GuardError, match="campo desconhecido"):
        guard.check([{**instance, "spec": {**instance["spec"], "extra": 1}}], {("kro.run/v1alpha1", "AksCluster"): aks})


EXEMPLOS = {
    "${schema.spec.nodeCount}": 2,
    "${schema.spec.location}": "brazilsouth",
    "${schema.spec.redundancy}": "Standard_LRS",
    "${schema.spec.vmSize}": "Standard_D4s_v5",
    "${schema.spec.sku}": "BasicV2",
    "${schema.spec.publisherEmail}": "apis@exemplo.com",
}


def _fill(value, key=""):
    """Troca as expressões do kro por valores de exemplo para validar o template contra o CRD real."""
    if isinstance(value, dict):
        return {k: _fill(v, k) for k, v in value.items()}
    if isinstance(value, list):
        return [_fill(v, key) for v in value]
    if isinstance(value, str) and "${" in value:
        return EXEMPLOS.get(value, re.sub(r"\$\{[^}]+\}", "exemplo", value))
    return value


@pytest.mark.skipif(not schemas.bundle_path().exists(), reason="CRDs do ASO não baixados (python -m adap.schemas)")
def test_templates_das_rgds_batem_com_os_crds_reais_do_aso():
    kinds = schemas.index()
    checked = 0
    for rgd in sorted((schemas.ROOT / "plugins").glob("*/assets/platform/rgd.yaml")):
        for resource in yaml.safe_load(rgd.read_text())["spec"]["resources"]:
            obj = _fill(resource["template"])
            obj["metadata"]["namespace"] = "exemplo"
            guard.check([obj], kinds)
            checked += 1
    assert checked == 6


def test_plugins_batem_com_o_blueprint_da_agent_folder_architect():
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
