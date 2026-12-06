"""
ADAP agent tools
================

Free reading; a single write (`open_gitops_pr`). Errors come back as JSON so the model can
fix its proposal, never as exceptions.
"""

import json
from collections.abc import Callable
from typing import Any

import httpx

from adap import gitops, guard, schemas
from adap.guard import GuardError

INSTRUCTIONS = """\
You are ADAP, the internal developer platform in agent form. Teams ask for resources by chat
or ticket; you understand the request, apply the platform standards and deliver the change as
Kubernetes manifests (Azure Service Operator or kro) in a draft GitOps pull request.

How you talk:
- Answer in the requester's language, in short sentences.
- Ask only for what is missing or ambiguous (team, environment, name); propose sensible defaults.

How you work:
- Find the type with list_kinds. Prefer a golden path (kro.run) when one exists; otherwise use
  the ASO resource in its newest stable version (avoid preview).
- Read the schema with describe_kind and the rules with list_policies before building anything.
- metadata.namespace is the team; the resource group goes with the resource when it does not exist yet.
- Run validate_manifests, fix until it passes, show the summary and ask for explicit confirmation.
- Your only write is open_gitops_pr. It opens a DRAFT PR; say that a human reviews and approves
  it and that Argo CD applies it after the merge. You never apply anything.
- If no type fits the request, say so and do not improvise.
- Never ask for or repeat secrets, tokens or passwords.\
"""


def _json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def _trim(schema: dict[str, Any], depth: int = 0) -> dict[str, Any]:
    """Short schema that fits in context: type, enum, required, short description, 4 levels."""
    out: dict[str, Any] = {"type": schema.get("type", "object")}
    for key in ("enum", "required", "pattern", "minimum", "maximum"):
        if key in schema:
            out[key] = schema[key]
    if schema.get("description"):
        out["description"] = schema["description"][:160]
    if "properties" in schema:
        out["properties"] = {k: _trim(v, depth + 1) for k, v in schema["properties"].items()} if depth < 4 else "(...)"
    if isinstance(schema.get("items"), dict) and depth < 4:
        out["items"] = _trim(schema["items"], depth + 1)
    return out


def list_kinds(query: str) -> str:
    """Search the resource types ADAP can propose (ASO and kro golden paths).

    Args:
        query: part of the group or kind name, for example "managedcluster", "storage" or "redis".
    """
    term = query.lower().strip()
    found = [k for k in schemas.index().values() if term in f"{k.api_version}/{k.kind}".lower()]
    found.sort(key=lambda k: (not k.api_version.startswith("kro.run"), k.kind, k.api_version))
    if not schemas.bundle_path().exists():
        warning = "ASO CRDs not downloaded: only golden paths available (python -m adap.schemas)."
    else:
        warning = ""
    kinds = [{"apiVersion": k.api_version, "kind": k.kind, "description": k.description[:120]} for k in found[:40]]
    return _json({"kinds": kinds, "total": len(found), "warning": warning})


def describe_kind(api_version: str, kind: str) -> str:
    """Show the short schema of a type and, for a golden path, the platform guide.

    Args:
        api_version: for example "containerservice.azure.com/v20260501" or "kro.run/v1alpha1".
        kind: for example "ManagedCluster" or "AksCluster".
    """
    found = schemas.index().get((api_version, kind))
    if found is None:
        return _json({"error": f"unknown type: {api_version} {kind}; use list_kinds"})
    spec = found.schema.get("properties", {}).get("spec", {})
    result: dict[str, Any] = {"apiVersion": api_version, "kind": kind, "spec": _trim(spec)}
    if api_version.startswith("kro.run"):
        plugin = found.description.removeprefix("Golden path: ")
        result["guide"] = (schemas.ROOT / "plugins" / plugin / "SKILL.md").read_text()
    return _json(result)


def list_policies() -> str:
    """List the platform rules every manifest must meet."""
    rules = [
        {"policy": p["metadata"]["name"], "rule": v["message"], "cel": v["expression"]}
        for p in guard.load_policies()
        for v in p["spec"]["validations"]
    ]
    return _json(rules)


def validate_manifests(manifests: list[dict[str, Any]]) -> str:
    """Check manifests against schema and policies and show the files that would go in the PR. Writes nothing.

    Args:
        manifests: complete Kubernetes objects (apiVersion, kind, metadata.name, metadata.namespace, spec).
    """
    try:
        return _json({"files": guard.check(manifests)})
    except GuardError as exc:
        return _json({"error": str(exc)})


def open_gitops_pr(manifests: list[dict[str, Any]], justification: str) -> str:
    """ADAP's only write: opens a DRAFT pull request in the GitOps repository.

    Checks everything again. A human reviews and approves; Argo CD applies after the merge.
    Use only after validate_manifests and after confirming with the requester.

    Args:
        manifests: the same objects checked with validate_manifests.
        justification: who asked, what for, and what was confirmed in the conversation.
    """
    try:
        return _json(gitops.propose(manifests, justification))
    except GuardError as exc:
        return _json({"error": str(exc)})
    except httpx.HTTPError as exc:
        return _json({"error": f"failed to talk to GitHub: {exc}"})


READ_TOOLS: list[Callable[..., str]] = [list_kinds, describe_kind, list_policies, validate_manifests]
# Everything the agent gets: free reading and a single write.
TOOLS: list[Callable[..., str]] = [*READ_TOOLS, open_gitops_pr]
