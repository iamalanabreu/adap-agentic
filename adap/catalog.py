"""
Catálogo de demandas
====================

Cada plugin em `plugins/<slug>/` declara um tipo de demanda em `assets/demand.yaml`.
O schema de entrada é fechado: sem campos extras e toda string com `enum` ou `pattern`
ancorado, para que nenhum valor vindo do modelo injete YAML nos arquivos gerados.
"""

import posixpath
from dataclasses import dataclass
from pathlib import Path
from string import Template
from typing import Any

import yaml
from jsonschema import Draft202012Validator

PLUGINS = Path(__file__).resolve().parents[1] / "plugins"


class DemandError(ValueError):
    """Demanda mal declarada ou entrada recusada."""


@dataclass(frozen=True)
class Demand:
    id: str
    title: str
    description: str
    folder: Path
    inputs: dict[str, Any]
    outputs: list[dict[str, str]]
    example: dict[str, Any]


def _check_closed_schema(demand_id: str, schema: dict[str, Any]) -> None:
    if schema.get("type") != "object" or schema.get("additionalProperties") is not False:
        raise DemandError(f"{demand_id}: entradas precisam de type: object e additionalProperties: false")
    for name, prop in schema.get("properties", {}).items():
        kind = prop.get("type")
        if kind == "string":
            pattern = prop.get("pattern", "")
            anchored = pattern.startswith("^") and pattern.endswith("$")
            if "enum" not in prop and not anchored:
                raise DemandError(f"{demand_id}: o campo {name} precisa de enum ou pattern ancorado (^...$)")
        elif kind != "integer":
            raise DemandError(f"{demand_id}: o campo {name} tem tipo {kind!r}; só string e integer")
    Draft202012Validator.check_schema(schema)


def _check_path(demand_id: str, path: str) -> None:
    clean = posixpath.normpath(path)
    if not clean.startswith("instances/") or not path.endswith((".yaml", ".yml")):
        raise DemandError(f"{demand_id}: caminho de saída inválido: {path}")


def plan(demand: Demand, inputs: dict[str, Any]) -> dict[str, str]:
    """Valida as entradas e devolve {caminho no repo GitOps: conteúdo}. Não grava nada."""
    errors = sorted(Draft202012Validator(demand.inputs).iter_errors(inputs), key=lambda e: list(e.path))
    if errors:
        raise DemandError("; ".join(f"{'/'.join(map(str, e.path)) or 'entradas'}: {e.message}" for e in errors))
    values = {k: str(v) for k, v in inputs.items()}
    files: dict[str, str] = {}
    for out in demand.outputs:
        path = Template(out["path"]).substitute(values)
        _check_path(demand.id, path)
        text = Template((demand.folder / "assets" / out["template"]).read_text()).substitute(values)
        try:
            list(yaml.safe_load_all(text))
        except yaml.YAMLError as exc:
            raise DemandError(f"{demand.id}: o template {out['template']} não gerou YAML válido: {exc}") from exc
        files[path] = text
    return files


def load(root: Path = PLUGINS) -> dict[str, Demand]:
    """Carrega e confere todos os tipos de demanda; um plugin quebrado derruba a carga."""
    demands: dict[str, Demand] = {}
    for spec_path in sorted(root.glob("*/assets/demand.yaml")):
        spec = yaml.safe_load(spec_path.read_text())
        demand = Demand(
            id=spec["id"],
            title=spec["title"],
            description=spec["description"],
            folder=spec_path.parents[1],
            inputs=spec["inputs"],
            outputs=spec["outputs"],
            example=spec["example"],
        )
        if demand.id in demands:
            raise DemandError(f"id de demanda duplicado: {demand.id}")
        _check_closed_schema(demand.id, demand.inputs)
        for out in demand.outputs:
            _check_path(demand.id, out["path"])
        plan(demand, demand.example)  # o exemplo do plugin precisa renderizar
        demands[demand.id] = demand
    return demands
