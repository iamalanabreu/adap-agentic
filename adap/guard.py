"""
Output guard
============

Checks the manifests the agent proposes before any write (ADR-0002): allowed group,
official schema of the type (no unknown field), platform CEL policies
(`platform/policies/`, ValidatingAdmissionPolicy format) and path in the GitOps repo.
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
    """Proposal refused; the message lists what to fix."""


def allowed_group(api_version: str) -> bool:
    group = api_version.rpartition("/")[0]
    return group.endswith(".azure.com") or group in ("kro.run", "adap.io")


def unknown_fields(value: Any, schema: dict[str, Any], path: str = "") -> list[str]:
    """Fields the API server would silently drop: the human would review something that is never applied."""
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


def _schema_has(schema: dict[str, Any], dotted: str) -> bool:
    for part in dotted.split("."):
        schema = schema.get("properties", {}).get(part)
        if schema is None:
            return False
    return True


def _matches(policy: dict[str, Any], kind: Kind) -> bool:
    """Resource rules, plus the by-characteristic filter: only types whose schema has the field."""
    field = (policy["metadata"].get("annotations") or {}).get("adap.io/when-schema-has")
    if field and not _schema_has(kind.schema, field):
        return False
    group = kind.api_version.rpartition("/")[0]
    for rule in policy["spec"]["matchConstraints"]["resourceRules"]:
        if {"*", group} & set(rule["apiGroups"]) and {"*", kind.plural} & set(rule["resources"]):
            return True
    return False


def _policy_errors(obj: dict[str, Any], kind: Kind, policies: Iterable[dict[str, Any]]) -> list[str]:
    env = celpy.Environment()
    errors = []
    for policy in policies:
        if not _matches(policy, kind):
            continue
        for rule in policy["spec"]["validations"]:
            try:
                result = env.program(env.compile(rule["expression"])).evaluate({"object": celpy.json_to_cel(obj)})
                ok = isinstance(result, celpy.celtypes.BoolType) and bool(result)
            except Exception:  # a field missing from the expression counts as a violation (fail closed)
                ok = False
            if not ok:
                errors.append(f"policy {policy['metadata']['name']}: {rule['message']}")
    return errors


WORKLOAD = ("kro.run", "Workload")


def _path(api_version: str, kind: str, namespace: str, name: str, spec: dict[str, Any] | None = None) -> str:
    """Where a manifest goes in the GitOps repo. A repository request stays outside what Argo CD applies;
    a workload goes where its environment cluster's Argo CD Application reads (ADR-0013)."""
    if (api_version.split("/")[0], kind) == ("adap.io", "RepositoryRequest"):
        return f"requests/repositories/{namespace}/{name}.yaml"
    if (api_version.split("/")[0], kind) == WORKLOAD:
        return f"workloads/{(spec or {})['environment']}/{namespace}/{name}.yaml"
    return f"instances/{namespace}/{api_version.split('/')[0]}/{kind.lower()}-{name}.yaml"


def check(
    manifests: list[dict[str, Any]],
    kinds: dict[tuple[str, str], Kind] | None = None,
    policies: list[dict[str, Any]] | None = None,
) -> dict[str, str]:
    """Return {path: YAML} or raise GuardError with every problem found."""
    kinds = schemas.index() if kinds is None else kinds
    policies = load_policies() if policies is None else policies
    if not manifests:
        raise GuardError("no manifests")
    errors: list[str] = []
    files: dict[str, str] = {}
    for i, obj in enumerate(manifests):
        where = f"manifest {i + 1}"
        if not isinstance(obj, dict):
            errors.append(f"{where}: must be an object")
            continue
        api_version, kind_name = str(obj.get("apiVersion", "")), str(obj.get("kind", ""))
        meta: dict[str, Any] = obj["metadata"] if isinstance(obj.get("metadata"), dict) else {}
        name, namespace = str(meta.get("name", "")), str(meta.get("namespace", ""))
        where = f"{where} ({kind_name} {name})"
        if not allowed_group(api_version):
            errors.append(f"{where}: group {api_version!r} is not allowed (*.azure.com, kro.run, adap.io)")
            continue
        kind = kinds.get((api_version, kind_name))
        if kind is None:
            errors.append(f"{where}: unknown type {api_version} {kind_name}; use list_kinds")
            continue
        if not DNS_LABEL.fullmatch(name) or not DNS_LABEL.fullmatch(namespace):
            errors.append(f"{where}: metadata.name and metadata.namespace must be DNS names (lowercase, -)")
            continue
        spec = obj["spec"] if isinstance(obj.get("spec"), dict) else {}
        if api_version.startswith("kro.run/") and "team" in spec and spec["team"] != namespace:
            errors.append(f"{where}: spec.team must be metadata.namespace, the team the instance belongs to")
        if (api_version.split("/")[0], kind_name) == WORKLOAD and not DNS_LABEL.fullmatch(str(spec.get("environment"))):
            errors.append(f"{where}: spec.environment must be a DNS name (lowercase, -)")
            continue
        if (api_version.split("/")[0], kind_name) == WORKLOAD and not name[0].isalpha():
            errors.append(f"{where}: a workload's name must start with a letter (its Service is named after it)")
            continue
        if set(meta) - {"name", "namespace", "labels", "annotations"} or "status" in obj:
            errors.append(f"{where}: only name, namespace, labels and annotations in metadata, and no status")
        body = {k: v for k, v in obj.items() if k not in ("apiVersion", "kind", "metadata")}
        schema = {k: v for k, v in kind.schema.items() if k not in ("properties", "required")}
        schema["required"] = [r for r in kind.schema.get("required", []) if r not in ("apiVersion", "kind", "metadata")]
        schema["properties"] = {k: v for k, v in kind.schema.get("properties", {}).items() if k != "metadata"}
        errors += [
            f"{where}: {'/'.join(map(str, e.path)) or '.'}: {e.message}"
            for e in Draft4Validator(schema).iter_errors(body)
        ]
        errors += [f"{where}: unknown field {f}" for f in unknown_fields(body, schema)]
        errors += [f"{where}: {e}" for e in _policy_errors(obj, kind, policies)]
        path = _path(api_version, kind_name, namespace, name, spec)
        if path in files:
            errors.append(f"{where}: duplicate manifest")
        files[path] = yaml.safe_dump(obj, sort_keys=False, allow_unicode=True)
    if errors:
        raise GuardError("; ".join(errors))
    return files
