"""
Inventory
=========

The GitOps repository is the catalog (ADR-0006). Delivered: a manifest under `instances/` on the
base branch, at the path `adap/guard.py` gives it (`instances/<team>/<group>/<kind>-<name>.yaml`),
a repository request under `requests/repositories/<team>/<name>.yaml` (ADR-0012), or a workload under
`workloads/<environment>/<team>/<name>.yaml` (ADR-0013), which is never shared and comes with its
current `spec`, so a new version can keep every other value.
Pending: an open ADAP proposal (branch `adap/proposal-*`, opened by `adap/gitops.py`).
Only reads. Without GITOPS_REPO and GITOPS_TOKEN, it returns an empty inventory (simulation).

Shared (ADR-0010): a delivered manifest of a team in ADAP_SHARED_TEAMS that carries the annotation
`adap.io/azure-id` with a well-formed Azure resource id. Every requester may list it, with that id,
to point their own resources at it. The owner decides, one resource at a time.
"""

import base64
import re
from collections.abc import Callable
from os import getenv
from typing import Any

import httpx
import yaml

from adap import authz
from adap.gitops import REPO
from adap.guard import GuardError

PATH = re.compile(r"^instances/([^/]+)/([^/]+)/([a-z0-9]+)-(.+)\.yaml$")
REQUEST = re.compile(r"^requests/repositories/([^/]+)/([^/]+)\.yaml$")
WORKLOAD = re.compile(r"^workloads/([^/]+)/([^/]+)/([^/]+)\.yaml$")
PROPOSAL = "adap/proposal-"
MAX_PENDING = 30
AZURE_ID = "adap.io/azure-id"
ARM_ID = re.compile(r"^/subscriptions/[0-9a-f-]{36}/resourceGroups/[\w.()-]+/providers/[\w.]+(/[\w.-]+){2,}$", re.I)
MAX_SHARED = 50
MAX_WORKLOADS = 50
TRUNCATED = "the repository tree is too large and came back truncated: the list may be incomplete"


def _github(repo: str, token: str, client: httpx.Client | None) -> tuple[httpx.Client, Callable[..., Any]]:
    """A GitHub client for the GitOps repository and a `get(path, **params)` that reads it as JSON."""
    if not REPO.match(repo):
        raise GuardError("GITOPS_REPO must be owner/repo")
    gh = client or httpx.Client(base_url="https://api.github.com", timeout=30)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    def get(path: str, /, **params: Any) -> Any:
        response = gh.get(f"/repos/{repo}{path}", params=params, headers=headers)
        response.raise_for_status()
        return response.json()

    return gh, get


def _instance(path: str) -> dict[str, Any] | None:
    request = REQUEST.match(path)
    if request:
        team, name = request.groups()
        return {"team": team, "group": "adap.io", "kind": "repositoryrequest", "name": name, "path": path}
    workload = WORKLOAD.match(path)
    if workload:
        environment, team, name = workload.groups()
        return {
            "team": team,
            "group": "kro.run",
            "kind": "workload",
            "name": name,
            "environment": environment,
            "path": path,
        }
    match = PATH.match(path)
    if match is None:
        return None
    team, group, kind, name = match.groups()
    return {"team": team, "group": group, "kind": kind, "name": name, "path": path}


def _matches(instance: dict[str, Any], team: str, kind: str) -> bool:
    return (not team or instance["team"] == team) and kind.lower() in instance["kind"]


def _wanted(instance: dict[str, Any], team: str, kind: str, teams: list[str] | None) -> bool:
    """The filter, and whether the requester may see it: one of their teams, or shared by its owner."""
    mine = teams is None or instance["team"] in teams
    return (mine or bool(instance.get("shared"))) and _matches(instance, team, kind)


def shared_teams() -> list[str]:
    """The teams whose marked resources every requester may list; none unless the operator names them."""
    return [name.strip() for name in getenv("ADAP_SHARED_TEAMS", "").split(",") if name.strip()]


def _manifest(blob: dict[str, Any]) -> Any:
    """The YAML a GitHub blob holds, or None when it is not readable YAML."""
    try:
        return yaml.safe_load(base64.b64decode(blob.get("content", "")))
    except ValueError, TypeError, yaml.YAMLError:
        return None


def _azure_id(blob: dict[str, Any]) -> str | None:
    """The Azure resource id its owner published on the manifest, if it is one."""
    try:
        found = _manifest(blob)["metadata"]["annotations"][AZURE_ID]
    except KeyError, TypeError:
        return None
    return found if isinstance(found, str) and ARM_ID.match(found) else None


def _spec(blob: dict[str, Any]) -> dict[str, Any] | None:
    """The spec of a workload manifest, if the file holds one."""
    try:
        found = _manifest(blob)["spec"]
    except KeyError, TypeError:
        return None
    return found if isinstance(found, dict) else None


def instances(
    team: str = "",
    kind: str = "",
    *,
    repo: str | None = None,
    token: str | None = None,
    base: str | None = None,
    client: httpx.Client | None = None,
    requester: authz.Requester | None = None,
) -> dict[str, Any]:
    """What was delivered and what waits for approval, optionally for one team and one kind.

    With a requester (ADR-0007), only their teams, and asking for another team raises before any HTTP call.
    """
    sharing = shared_teams()
    if team and team not in sharing:
        authz.check_team(requester, team)
    teams = requester["teams"] if requester else None
    repo = repo or getenv("GITOPS_REPO")
    token = token or getenv("GITOPS_TOKEN")
    base = base or getenv("GITOPS_BASE", "main")
    if not repo or not token:
        reason = "GITOPS_REPO or GITOPS_TOKEN missing"
        return {"simulated": True, "instances": [], "pending": [], "reason": reason}
    gh, get = _github(repo, token, client)
    with gh:
        tree = get(f"/git/trees/{base}", recursive=1)
        entries = [(i, e.get("sha")) for e in tree["tree"] if e["type"] == "blob" and (i := _instance(e["path"]))]
        delivered: list[dict[str, Any]] = [i for i, _ in entries]
        marked = [
            (i, sha)
            for i, sha in entries
            if sha and i["team"] in sharing and i["kind"] != "workload" and _matches(i, team, kind)
        ]
        for instance, sha in marked[:MAX_SHARED]:
            azure_id = _azure_id(get(f"/git/blobs/{sha}"))
            if azure_id:
                instance.update(shared=True, azure_id=azure_id)
        workloads = [
            (i, sha) for i, sha in entries if sha and i["kind"] == "workload" and _wanted(i, team, kind, teams)
        ]
        for instance, sha in workloads[:MAX_WORKLOADS]:
            spec = _spec(get(f"/git/blobs/{sha}"))
            if spec is not None:
                instance["spec"] = spec
        proposals = [p for p in get("/pulls", state="open", per_page=100) if p["head"]["ref"].startswith(PROPOSAL)]
        pending = []
        for pr in proposals[:MAX_PENDING]:
            files = [i for f in get(f"/pulls/{pr['number']}/files") if (i := _instance(f["filename"]))]
            files = [i for i in files if _wanted(i, team, kind, teams)]
            if files:
                pending.append({"pr": pr["number"], "url": pr["html_url"], "title": pr["title"], "instances": files})
    found: dict[str, Any] = {
        "simulated": False,
        "source": f"{repo}@{base}",
        "instances": [i for i in delivered if _wanted(i, team, kind, teams)],
        "pending": pending,
    }
    warnings = []
    if tree.get("truncated"):
        warnings.append(TRUNCATED)
    if len(proposals) > MAX_PENDING:
        warnings.append(f"only the first {MAX_PENDING} of {len(proposals)} open proposals were read")
    if len(workloads) > MAX_WORKLOADS:
        warnings.append(f"only the first {MAX_WORKLOADS} of {len(workloads)} workloads came with their spec")
    if len(marked) > MAX_SHARED:
        warnings.append(f"only the first {MAX_SHARED} of {len(marked)} manifests of shared teams were read")
    if warnings:
        found["warnings"] = warnings
    return found
