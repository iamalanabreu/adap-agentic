"""Demanda como dado: carga do catálogo, schema fechado e renderização."""

from pathlib import Path
from typing import Any

import pytest
import yaml

from adap import catalog
from adap.catalog import DemandError

DEMAND: dict[str, Any] = {
    "id": "exemplo-bucket",
    "title": "Bucket de exemplo",
    "description": "Cria um bucket.",
    "example": {"name": "meu-bucket", "team": "time-a", "size": 10},
    "inputs": {
        "type": "object",
        "additionalProperties": False,
        "required": ["name", "team", "size"],
        "properties": {
            "name": {"type": "string", "pattern": "^[a-z][a-z0-9-]{2,20}$"},
            "team": {"type": "string", "enum": ["time-a", "time-b"]},
            "size": {"type": "integer", "minimum": 1, "maximum": 100},
        },
    },
    "outputs": [{"path": "instances/buckets/$team/$name.yaml", "template": "instance.yaml"}],
}
TEMPLATE = (
    "apiVersion: kro.run/v1alpha1\nkind: Bucket\nmetadata:\n  name: $name\n  namespace: $team\nspec:\n  size: $size\n"
)


def write_plugin(root: Path, demand: dict, template: str = TEMPLATE, slug: str = "exemplo-bucket") -> Path:
    assets = root / slug / "assets"
    assets.mkdir(parents=True)
    (root / slug / "SKILL.md").write_text("---\nname: x\ndescription: y\n---\n# Guia\n")
    (assets / "demand.yaml").write_text(yaml.safe_dump(demand))
    (assets / "instance.yaml").write_text(template)
    return root


def test_carrega_e_renderiza(tmp_path):
    demands = catalog.load(write_plugin(tmp_path, DEMAND))
    files = catalog.plan(demands["exemplo-bucket"], {"name": "abc", "team": "time-b", "size": 5})
    assert list(files) == ["instances/buckets/time-b/abc.yaml"]
    assert yaml.safe_load(files["instances/buckets/time-b/abc.yaml"])["spec"]["size"] == 5


@pytest.mark.parametrize(
    "entradas",
    [
        {"name": "abc", "team": "time-z", "size": 5},  # fora do enum
        {"name": "abc\nkind: Secret", "team": "time-a", "size": 5},  # injeção de YAML
        {"name": "abc", "team": "time-a", "size": 5, "extra": "x"},  # campo a mais
        {"name": "abc", "team": "time-a"},  # falta campo
        {"name": "abc", "team": "time-a", "size": 500},  # acima do máximo
    ],
)
def test_recusa_entrada_fora_do_schema(tmp_path, entradas):
    demand = catalog.load(write_plugin(tmp_path, DEMAND))["exemplo-bucket"]
    with pytest.raises(DemandError):
        catalog.plan(demand, entradas)


def test_recusa_schema_aberto(tmp_path):
    aberto = {**DEMAND, "inputs": {**DEMAND["inputs"], "additionalProperties": True}}
    with pytest.raises(DemandError, match="additionalProperties"):
        catalog.load(write_plugin(tmp_path, aberto))


def test_recusa_string_sem_enum_nem_pattern(tmp_path):
    props = {**DEMAND["inputs"]["properties"], "name": {"type": "string"}}
    livre = {**DEMAND, "inputs": {**DEMAND["inputs"], "properties": props}}
    with pytest.raises(DemandError, match="name"):
        catalog.load(write_plugin(tmp_path, livre))


def test_recusa_pattern_sem_ancora(tmp_path):
    props = {**DEMAND["inputs"]["properties"], "name": {"type": "string", "pattern": "[a-z]+"}}
    solto = {**DEMAND, "inputs": {**DEMAND["inputs"], "properties": props}}
    with pytest.raises(DemandError, match="name"):
        catalog.load(write_plugin(tmp_path, solto))


def test_recusa_caminho_que_escapa(tmp_path):
    fuga = {**DEMAND, "outputs": [{"path": "instances/../../$name.yaml", "template": "instance.yaml"}]}
    with pytest.raises(DemandError, match="caminho"):
        catalog.load(write_plugin(tmp_path, fuga))


def test_recusa_template_que_nao_gera_yaml(tmp_path):
    with pytest.raises(DemandError, match="YAML"):
        catalog.load(write_plugin(tmp_path, DEMAND, template="a: [\n$name"))


def test_recusa_id_duplicado(tmp_path):
    write_plugin(tmp_path, DEMAND, slug="um")
    write_plugin(tmp_path, DEMAND, slug="dois")
    with pytest.raises(DemandError, match="duplicad"):
        catalog.load(tmp_path)


def test_plugins_do_repo_carregam_e_o_exemplo_renderiza():
    demands = catalog.load()
    assert {"recurso-storage", "cluster-aks", "servico-apim", "repo-pipeline"} <= set(demands)
    for demand in demands.values():
        assert catalog.plan(demand, demand.example)


def test_rgd_aceita_exatamente_os_campos_da_demanda():
    """A instância kro gerada só usa campos que a RGD do plugin declara, e vice-versa."""
    for demand in catalog.load().values():
        rgd_path = demand.folder / "assets" / "platform" / "rgd.yaml"
        if not rgd_path.exists():
            continue
        rgd = yaml.safe_load(rgd_path.read_text())
        rgd_fields = set(rgd["spec"]["schema"]["spec"])
        for text in catalog.plan(demand, demand.example).values():
            instance = yaml.safe_load(text)
            assert instance["kind"] == rgd["spec"]["schema"]["kind"]
            assert set(instance["spec"]) == rgd_fields, demand.id


def test_plugins_batem_com_o_blueprint_da_agent_folder_architect():
    import json
    import subprocess
    import sys

    root = Path(__file__).resolve().parents[1]
    architect = root / ".agents/skills/agent-folder-architect/scripts/architect.py"
    for blueprint in sorted((root / "plugins/.blueprints").glob("*.json")):
        folder = root / "plugins" / blueprint.stem
        cmd = [sys.executable, str(architect), "validate", "--spec", str(blueprint), "--folder", str(folder)]
        out = subprocess.run([*cmd, "--layout", "hermes"], capture_output=True, text=True, check=False)
        assert json.loads(out.stdout)["ok"], out.stdout
