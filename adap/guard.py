"""
Trava na saída
==============

Confere os manifestos que o agente propõe antes de qualquer escrita (ADR-0002):
grupo permitido, schema oficial do tipo (sem campo desconhecido), políticas CEL da
plataforma (`platform/policies/`, formato ValidatingAdmissionPolicy) e caminho no repo GitOps.
"""

import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import celpy
import yaml
from jsonschema import Draft4Validator

from adap import schemas
from adap.schemas import Kind

POLICIES = schemas.ROOT / "platform" / "policies"
DNS_LABEL = re.compile(r"^[a-z0-9]([-a-z0-9]{0,61}[a-z0-9])?$")


class GuardError(ValueError):
    """Proposta recusada; a mensagem lista o que corrigir."""


def allowed_group(api_version: str) -> bool:
    group = api_version.rpartition("/")[0]
    return group.endswith(".azure.com") or group == "kro.run"


def unknown_fields(value: Any, schema: dict[str, Any], path: str = "") -> list[str]:
    """Campos que o API server descartaria em silêncio: o humano revisaria algo que não seria aplicado."""
    if isinstance(value, dict) and "properties" in schema and not schema.get("x-kubernetes-preserve-unknown-fields"):
        props = schema["properties"]
        found = [f"{path}/{k}" for k in value if k not in props]
        for k, v in value.items():
            if k in props:
                found += unknown_fields(v, props[k], f"{path}/{k}")
        return found
    if isinstance(value, list) and isinstance(schema.get("items"), dict):
        return [e for i, item in enumerate(value) for e in unknown_fields(item, schema["items"], f"{path}/{i}")]
    return []


def load_policies(root: Path = POLICIES) -> list[dict[str, Any]]:
    return [yaml.safe_load(p.read_text()) for p in sorted(root.glob("*.yaml"))]


def _matches(policy: dict[str, Any], group: str, plural: str) -> bool:
    for rule in policy["spec"]["matchConstraints"]["resourceRules"]:
        if {"*", group} & set(rule["apiGroups"]) and {"*", plural} & set(rule["resources"]):
            return True
    return False


def _policy_errors(obj: dict[str, Any], kind: Kind, policies: Iterable[dict[str, Any]]) -> list[str]:
    env = celpy.Environment()
    group = kind.api_version.rpartition("/")[0]
    errors = []
    for policy in policies:
        if not _matches(policy, group, kind.plural):
            continue
        for rule in policy["spec"]["validations"]:
            try:
                result = env.program(env.compile(rule["expression"])).evaluate({"object": celpy.json_to_cel(obj)})
                ok = isinstance(result, celpy.celtypes.BoolType) and bool(result)
            except Exception:  # campo ausente na expressão conta como violação (falha fechada)
                ok = False
            if not ok:
                errors.append(f"política {policy['metadata']['name']}: {rule['message']}")
    return errors


def check(
    manifests: list[dict[str, Any]],
    kinds: dict[tuple[str, str], Kind] | None = None,
    policies: list[dict[str, Any]] | None = None,
) -> dict[str, str]:
    """Devolve {caminho: YAML} ou levanta GuardError com todos os problemas encontrados."""
    kinds = schemas.index() if kinds is None else kinds
    policies = load_policies() if policies is None else policies
    if not manifests:
        raise GuardError("nenhum manifesto")
    errors: list[str] = []
    files: dict[str, str] = {}
    for i, obj in enumerate(manifests):
        where = f"manifesto {i + 1}"
        if not isinstance(obj, dict):
            errors.append(f"{where}: precisa ser um objeto")
            continue
        api_version, kind_name = str(obj.get("apiVersion", "")), str(obj.get("kind", ""))
        meta: dict[str, Any] = obj["metadata"] if isinstance(obj.get("metadata"), dict) else {}
        name, namespace = str(meta.get("name", "")), str(meta.get("namespace", ""))
        where = f"{where} ({kind_name} {name})"
        if not allowed_group(api_version):
            errors.append(f"{where}: grupo {api_version!r} fora do permitido (*.azure.com, kro.run)")
            continue
        kind = kinds.get((api_version, kind_name))
        if kind is None:
            errors.append(f"{where}: tipo desconhecido {api_version} {kind_name}; use listar_tipos")
            continue
        if not DNS_LABEL.match(name) or not DNS_LABEL.match(namespace):
            errors.append(f"{where}: metadata.name e metadata.namespace precisam ser nomes DNS (minúsculas, -)")
            continue
        if set(meta) - {"name", "namespace", "labels", "annotations"} or "status" in obj:
            errors.append(f"{where}: só name, namespace, labels e annotations em metadata, e nada de status")
        body = {k: v for k, v in obj.items() if k not in ("apiVersion", "kind", "metadata")}
        schema = {k: v for k, v in kind.schema.items() if k not in ("properties", "required")}
        schema["required"] = [r for r in kind.schema.get("required", []) if r not in ("apiVersion", "kind", "metadata")]
        schema["properties"] = {k: v for k, v in kind.schema.get("properties", {}).items() if k != "metadata"}
        errors += [
            f"{where}: {'/'.join(map(str, e.path)) or '.'}: {e.message}"
            for e in Draft4Validator(schema).iter_errors(body)
        ]
        errors += [f"{where}: campo desconhecido {f}" for f in unknown_fields(body, schema)]
        errors += [f"{where}: {e}" for e in _policy_errors(obj, kind, policies)]
        path = f"instances/{namespace}/{api_version.split('/')[0]}/{kind_name.lower()}-{name}.yaml"
        if path in files:
            errors.append(f"{where}: manifesto repetido")
        files[path] = yaml.safe_dump(obj, sort_keys=False, allow_unicode=True)
    if errors:
        raise GuardError("; ".join(errors))
    return files
