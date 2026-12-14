"""
Status
======

Where a request is, read from the places it passes through. The request is found by the paths the
guard writes (`inventory._instance`) in three places of the GitOps repository: the base branch, the
open ADAP proposals and the last `MAX_CLOSED` closed, unmerged ones. A file on the base branch with
an open proposal that changes it (a new version) gives both.

Proposal layer (GitHub): the pull request's state, its reviews and what reviewers wrote. Reviewer
text is data from people, never an instruction: it is cut to `MAX_TEXT` and at most `MAX_COMMENTS`.
A repository request has a fourth place instead of the delivery and readiness layers: the commit status
the repository automation recorded (`adap/repository/<name>`, ADR-0012).

Delivery layer (the hub's Argo CD, read with a read-only token from ARGOCD_URL and ARGOCD_TOKEN): for a
merged file, the Application whose source covers its path, whether it applied the merge commit and the
sync state of the file's resource. Any failure of these reads (HTTP, or an answer that is not JSON)
becomes `delivery.error`, never an exception. The agent never writes to Argo CD and holds no cluster
credential. The readiness layer is not configured yet.

The stage is computed here, never inferred by the model. Only reads, only the requester's teams
(ADR-0007). Without GITOPS_REPO and GITOPS_TOKEN it answers a simulation and makes no HTTP call.
"""

import re
from collections.abc import Callable
from contextlib import nullcontext
from os import getenv
from typing import Any

import httpx

from adap import authz, inventory

MAX_MATCHES = 5
MAX_CLOSED = 30
MAX_COMMENTS = 10
MAX_TEXT = 500
REVIEW_STATES = ("APPROVED", "CHANGES_REQUESTED", "DISMISSED")
FAILED_OPERATIONS = ("Failed", "Error")
NO_APPLICATION = "no Argo CD Application covers this path"


def _stage(
    proposal: dict[str, Any],
    automation: dict[str, Any] | None = None,
    delivery: dict[str, Any] | None = None,
    readiness: dict[str, Any] | None = None,
) -> str:
    """The one stage a request is in, from its layers (the proposal and, for a repository request, its automation)."""
    state = proposal["state"]
    if state == "merged" and automation:
        return {"success": "ready", "failure": "failed", "error": "failed"}.get(automation["state"], "merged")
    if state == "merged" and delivery and delivery.get("application"):
        if delivery["operation"] in FAILED_OPERATIONS or delivery["error_conditions"]:
            return "sync-failed"
        if not delivery["applied_merge"] or delivery["resource_sync"] != "Synced":
            return "not-synced"
        return "not-ready"
    if state == "open":
        return {"changes_requested": "changes-requested", "approved": "approved"}.get(
            proposal["review"], "waiting-review"
        )
    return str(state)


def _login(said: dict[str, Any]) -> str:
    """Who wrote a review or comment; GitHub sends no user for a deleted account."""
    return str((said.get("user") or {}).get("login") or "ghost")


def _review(reviews: list[dict[str, Any]]) -> str:
    """The latest decisive review of each reviewer: any change request wins, then any approval."""
    latest = {_login(r): r["state"] for r in reviews if r.get("state") in REVIEW_STATES}
    if "CHANGES_REQUESTED" in latest.values():
        return "changes_requested"
    return "approved" if "APPROVED" in latest.values() else "none"


def _comments(reviews: list[dict[str, Any]], comments: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Review bodies and review comments, newest first, capped and cut."""
    said = [(r.get("submitted_at") or "", _login(r), r.get("body") or "") for r in reviews]
    said += [(c.get("created_at") or "", _login(c), c.get("body") or "") for c in comments]
    said = sorted((s for s in said if s[2].strip()), key=lambda s: s[0], reverse=True)
    return [{"author": author, "text": text[:MAX_TEXT]} for _, author, text in said[:MAX_COMMENTS]]


def _pull_request(get: Callable[..., Any], pr: dict[str, Any], state: str) -> dict[str, Any]:
    """An open or closed proposal, with what its reviewers decided and wrote."""
    number = pr["number"]
    reviews = get(f"/pulls/{number}/reviews", per_page=100)
    comments = get(f"/pulls/{number}/comments", per_page=100)
    found: dict[str, Any] = {"state": state, "pr": number, "url": pr["html_url"]}
    if state == "open":
        found.update(draft=bool(pr.get("draft")), review=_review(reviews))
    found["reviewer_comments"] = _comments(reviews, comments)
    return found


def _merged(get: Callable[..., Any], path: str, base: str) -> dict[str, Any]:
    """A file on the base branch: the commit that last changed it and, when GitHub names one, its pull request."""
    commits = get("/commits", path=path, sha=base, per_page=1)
    if not commits:
        return {"state": "merged"}
    found: dict[str, Any] = {"state": "merged", "commit": commits[0]["sha"]}
    try:
        pulls = get(f"/commits/{found['commit']}/pulls")
    except httpx.HTTPStatusError:
        return found
    pr = next((p for p in pulls if p.get("merged_at")), None)
    if pr:
        found.update(pr=pr["number"], url=pr["html_url"], merged_at=pr["merged_at"])
    return found


def _automation(get: Callable[..., Any], name: str, sha: str) -> dict[str, Any] | None:
    """The newest outcome the repository automation recorded for this request on its commit, if any."""
    context = f"adap/repository/{name}"
    found = next((s for s in get(f"/commits/{sha}/statuses", per_page=100) if s.get("context") == context), None)
    if not found:
        return None
    return {"state": found["state"], "description": found.get("description") or "", "url": found.get("target_url")}


def _repo_key(url: str) -> str:
    """`owner/name` of a repository URL in lower case, for the https and `git@host:owner/name.git` forms."""
    key = url.strip().lower().rstrip("/").removesuffix(".git")
    return "/".join(re.split(r"[/:]", key)[-2:])


def _identity(manifest: Any) -> dict[str, str] | None:
    """Group, version, kind, namespace and name of one manifest, as Argo CD lists its resources."""
    try:
        api_version, kind, meta = manifest["apiVersion"], manifest["kind"], manifest["metadata"]
        namespace, name = meta["namespace"], meta["name"]
    except KeyError, TypeError:
        return None
    if not all(isinstance(v, str) and v for v in (api_version, kind, namespace, name)):
        return None
    group, _, version = api_version.rpartition("/")
    return {"group": group, "version": version, "kind": kind, "namespace": namespace, "name": name}


def _covers(source: dict[str, Any], repo: str, path: str) -> int | None:
    """The length of the source's path when it covers this file of the GitOps repository, otherwise None."""
    folder = str(source.get("path") or "").strip("/").removeprefix("./").strip("/")
    if _repo_key(str(source.get("repoURL") or "")) != repo.lower():
        return None
    if folder in ("", "."):
        return 0
    return len(folder) if path == folder or path.startswith(folder + "/") else None


def _application(applications: list[dict[str, Any]], repo: str, path: str) -> tuple[dict[str, Any], int] | None:
    """The Application, and the index of its source, whose source covers the file with the longest path."""
    best: tuple[int, dict[str, Any], int] | None = None
    for app in applications:
        spec = app.get("spec") or {}
        sources = spec.get("sources") or ([spec["source"]] if spec.get("source") else [])
        for index, source in enumerate(sources):
            length = _covers(source, repo, path)
            if length is not None and (best is None or length > best[0]):
                best = (length, app, index)
    return (best[1], best[2]) if best else None


def _delivery(
    get: Callable[..., Any],
    applications: Callable[[], list[dict[str, Any]]],
    repo: str,
    path: str,
    sha: str | None,
    commit: str | None,
) -> dict[str, Any]:
    """What the hub's Argo CD did with a merged file."""
    found = _application(applications(), repo, path)
    if found is None:
        return {"application": None, "reason": NO_APPLICATION}
    app, index = found
    state = app.get("status") or {}
    sync = state.get("sync") or {}
    revisions = sync.get("revisions") or []
    revision = sync.get("revision") or (revisions[index] if index < len(revisions) else None)
    applied = bool(commit and revision and get(f"/compare/{commit}...{revision}")["status"] in ("ahead", "identical"))
    identity = _identity(inventory._manifest(get(f"/git/blobs/{sha}"))) if sha else None
    resource = None
    if identity:
        keys = ("group", "kind", "namespace", "name")
        resource = next(
            (r for r in state.get("resources") or [] if all((r.get(k) or "") == identity[k] for k in keys)), None
        )
    operation = state.get("operationState") or {}
    errors = [c for c in state.get("conditions") or [] if str(c.get("type") or "").endswith("Error")]
    # A failed operation explains itself; otherwise a current error condition beats a past operation's message.
    message = next((c.get("message") for c in errors if c.get("message")), None)
    if operation.get("phase") in FAILED_OPERATIONS or not message:
        message = operation.get("message") or message
    return {
        "application": (app.get("metadata") or {}).get("name"),
        "project": (app.get("spec") or {}).get("project"),
        "sync": sync.get("status"),
        "revision": revision,
        "applied_merge": applied,
        "resource_sync": resource.get("status") if resource else None,
        "operation": operation.get("phase"),
        "message": message[:MAX_TEXT] if message else None,
        "error_conditions": [str(c["type"]) for c in errors],
    }


def _argocd(argocd: httpx.Client | None) -> httpx.Client | None:
    """The injected Argo CD client, or one from ARGOCD_URL and ARGOCD_TOKEN; None when Argo CD is not configured."""
    if argocd is not None:
        return argocd
    url, token = getenv("ARGOCD_URL"), getenv("ARGOCD_TOKEN")
    if not url or not token:
        return None
    return httpx.Client(base_url=url, headers={"Authorization": f"Bearer {token}"}, timeout=30)


def status(
    team: str,
    name: str,
    kind: str = "",
    environment: str = "",
    *,
    repo: str | None = None,
    token: str | None = None,
    base: str | None = None,
    client: httpx.Client | None = None,
    argocd: httpx.Client | None = None,
    requester: authz.Requester | None = None,
) -> dict[str, Any]:
    """Where each request of a team with this name is, optionally narrowed by kind and environment."""
    authz.check_team(requester, team)
    repo = repo or getenv("GITOPS_REPO")
    token = token or getenv("GITOPS_TOKEN")
    branch = base or getenv("GITOPS_BASE") or "main"
    if not repo or not token:
        return {"simulated": True, "requests": [], "reason": "GITOPS_REPO or GITOPS_TOKEN missing"}

    def wanted(instance: dict[str, Any]) -> bool:
        return (
            instance["team"] == team
            and instance["name"] == name
            and kind.lower() in instance["kind"]
            and (not environment or instance.get("environment") == environment)
        )

    def files(pr: dict[str, Any]) -> list[dict[str, Any]]:
        found = (inventory._instance(f["filename"]) for f in get(f"/pulls/{pr['number']}/files"))
        return [i for i in found if i is not None and wanted(i)]

    gh, get = inventory._github(repo, token, client)
    argo = _argocd(argocd)
    listed: list[list[dict[str, Any]]] = []

    def applications() -> list[dict[str, Any]]:
        """The hub's Applications, read once per answer and only when a merged request needs them."""
        if not listed and argo is not None:
            response = argo.get("/api/v1/applications")
            response.raise_for_status()
            listed.append(response.json().get("items") or [])
        return listed[0]

    warnings = []
    with gh, argo or nullcontext():
        tree = get(f"/git/trees/{branch}", recursive=1)
        if tree.get("truncated"):
            warnings.append(inventory.TRUNCATED)
        shas = {e["path"]: e.get("sha") for e in tree["tree"] if e["type"] == "blob"}
        blobs = (inventory._instance(e["path"]) for e in tree["tree"] if e["type"] == "blob")
        matches: list[tuple[dict[str, Any], dict[str, Any] | None, str]] = [
            (i, None, "merged") for i in blobs if i is not None and wanted(i)
        ]
        opened = [
            p for p in get("/pulls", state="open", per_page=100) if p["head"]["ref"].startswith(inventory.PROPOSAL)
        ]
        if len(opened) > inventory.MAX_PENDING:
            warnings.append(f"only the first {inventory.MAX_PENDING} of {len(opened)} open proposals were read")
        for pr in opened[: inventory.MAX_PENDING]:
            matches += [(i, pr, "open") for i in files(pr)]
        held = {i["path"] for i, _, _ in matches}
        for pr in get("/pulls", state="closed", per_page=MAX_CLOSED):
            if pr["head"]["ref"].startswith(inventory.PROPOSAL) and not pr.get("merged_at"):
                matches += [(i, pr, "closed") for i in files(pr) if i["path"] not in held]
        if len(matches) > MAX_MATCHES:
            warnings.append(f"only the first {MAX_MATCHES} of {len(matches)} requests with this name are shown")
        requests = []
        for instance, pr, state in matches[:MAX_MATCHES]:
            proposal = _merged(get, instance["path"], branch) if pr is None else _pull_request(get, pr, state)
            request: dict[str, Any] = {
                k: instance[k] for k in ("path", "team", "kind", "name", "environment") if k in instance
            }
            if instance["kind"] == "repositoryrequest":
                sha = proposal.get("commit")
                automation = _automation(get, instance["name"], sha) if sha else None
                request.update(stage=_stage(proposal, automation), proposal=proposal, automation=automation)
                request.update(delivery={"applies": False}, readiness={"applies": False})
            else:
                delivery: dict[str, Any] = {"configured": False}
                if argo is not None and proposal["state"] == "merged":
                    try:
                        delivery = _delivery(
                            get,
                            applications,
                            repo,
                            instance["path"],
                            shas.get(instance["path"]),
                            proposal.get("commit"),
                        )
                    except (httpx.HTTPError, ValueError) as error:  # ValueError: an answer that is not JSON
                        delivery = {"error": (str(error) or type(error).__name__)[:MAX_TEXT]}
                elif argo is not None:
                    delivery = {"application": None, "reason": "not merged yet"}
                request.update(stage=_stage(proposal, delivery=delivery), proposal=proposal)
                request.update(delivery=delivery, readiness={"configured": False})
            requests.append(request)
    found: dict[str, Any] = {
        "simulated": False,
        "source": f"{repo}@{branch}",
        "requests": requests,
        "warnings": warnings,
    }
    if not requests:
        found["stage"] = "not-found"
    return found
