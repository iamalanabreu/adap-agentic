"""
Inventory
=========

The GitOps repository is the catalog (ADR-0006). Delivered: a manifest under `instances/` on the
base branch, at the path `adap/guard.py` gives it (`instances/<team>/<group>/<kind>-<name>.yaml`).
Pending: an open ADAP proposal (branch `adap/proposal-*`, opened by `adap/gitops.py`).
Only reads. Without GITOPS_REPO and GITOPS_TOKEN, it returns an empty inventory (simulation).
"""

import re
from os import getenv
from typing import Any

import httpx

from adap import authz
from adap.gitops import REPO
from adap.guard import GuardError

PATH = re.compile(r"^instances/([^/]+)/([^/]+)/([a-z0-9]+)-(.+)\.yaml$")
PROPOSAL = "adap/proposal-"
MAX_PENDING = 30


def _instance(path: str) -> dict[str, str] | None:
    match = PATH.match(path)
    if match is None:
        return None
    team, group, kind, name = match.groups()
    return {"team": team, "group": group, "kind": kind, "name": name, "path": path}


def _wanted(instance: dict[str, str], team: str, kind: str, teams: list[str] | None) -> bool:
    if teams is not None and instance["team"] not in teams:
        return False
    return (not team or instance["team"] == team) and kind.lower() in instance["kind"]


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
    if team:
        authz.check_team(requester, team)
    teams = requester["teams"] if requester else None
    repo = repo or getenv("GITOPS_REPO")
    token = token or getenv("GITOPS_TOKEN")
    base = base or getenv("GITOPS_BASE", "main")
    if not repo or not token:
        reason = "GITOPS_REPO or GITOPS_TOKEN missing"
        return {"simulated": True, "instances": [], "pending": [], "reason": reason}
    if not REPO.match(repo):
        raise GuardError("GITOPS_REPO must be owner/repo")
    gh = client or httpx.Client(base_url="https://api.github.com", timeout=30)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    def get(path: str, **params: Any) -> Any:
        response = gh.get(f"/repos/{repo}{path}", params=params, headers=headers)
        response.raise_for_status()
        return response.json()

    with gh:
        tree = get(f"/git/trees/{base}", recursive=1)
        delivered = [i for e in tree["tree"] if e["type"] == "blob" and (i := _instance(e["path"]))]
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
        warnings.append("the repository tree is too large and came back truncated: the list may be incomplete")
    if len(proposals) > MAX_PENDING:
        warnings.append(f"only the first {MAX_PENDING} of {len(proposals)} open proposals were read")
    if warnings:
        found["warnings"] = warnings
    return found
