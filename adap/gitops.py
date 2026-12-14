"""
Locked output
=============

ADAP's only write: checks the manifests with the guard (adap/guard.py) and opens a draft pull
request in the GitOps repository. A human approves; Argo CD applies.
Without GITOPS_REPO and GITOPS_TOKEN, it returns the files and writes nothing (simulation).

The commit reaches the repository over the GitHub API (default) or, with GITOPS_TRANSPORT=git,
with `git push` using the git credentials of the machine (GITOPS_GIT_URL overrides the clone URL).
The pull request is always opened over the API, as a draft.
"""

import hashlib
import json
import re
import subprocess
import tempfile
from os import getenv
from pathlib import Path
from typing import Any

import httpx

from adap import authz, contracts, docs, ecosystem, guard
from adap.guard import GuardError

REPO = re.compile(r"^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$")
NO_STANDARD = "adap/no-standard"
TRANSPORTS = ("api", "git")
REQUESTED_BY = "adap.io/requested-by"
AUTHOR = ("ADAP agent", "adap-agent@users.noreply.github.com")


def _git(*args: str, cwd: str | None = None) -> str:
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=120)
    if done.returncode != 0:
        raise GuardError(f"git {args[0]} failed: {done.stderr.strip()[-300:]}")
    return done.stdout


def _push_git(url: str, base: str, branch: str, title: str, files: dict[str, str]) -> None:
    """One commit with the files on a new branch, pushed with the machine's git credentials."""
    if _git("ls-remote", "--heads", url, branch).strip():
        raise GuardError(f"a proposal with these manifests is already open (branch {branch})")
    with tempfile.TemporaryDirectory(prefix="adap-gitops-") as work:
        _git("clone", "-q", "--depth", "1", "--branch", base, url, work)
        for path, content in files.items():
            target = Path(work, path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content)
        _git("checkout", "-q", "-b", branch, cwd=work)
        _git("add", "--", *files, cwd=work)
        name, email = AUTHOR
        _git("-c", f"user.name={name}", "-c", f"user.email={email}", "commit", "-q", "-m", title, cwd=work)
        _git("push", "-q", "origin", f"HEAD:refs/heads/{branch}", cwd=work)


def _has_standard(manifest: dict[str, Any]) -> bool:
    """A golden path (kro.run), a repository request (the organization's template) or a reviewed note."""
    api_version, kind = str(manifest.get("apiVersion", "")), str(manifest.get("kind", ""))
    if api_version.startswith("kro.run/") or (api_version.startswith("adap.io/") and kind == "RepositoryRequest"):
        return True
    return contracts.standard(api_version, kind) is not None


def _annotations(manifest: dict[str, Any], sub: str) -> dict[str, Any]:
    return {**manifest["metadata"].get("annotations", {}), REQUESTED_BY: sub}


def _check(
    request: dict[str, Any], manifests: list[dict[str, Any]], choices: list[dict[str, str]], review_points: list[str]
) -> tuple[bool, str]:
    """Contract (contracts/proposal.schema.json) plus what a schema cannot say. Returns (has_standard, PR sections)."""
    proposal = {"request": request, "manifests": manifests, "choices": choices, "review_points": review_points}
    problems = contracts.errors("proposal", proposal)
    if problems:
        raise GuardError("proposal breaks the contract: " + "; ".join(problems))
    if any(m["metadata"]["namespace"] != request["team"] for m in manifests):
        raise GuardError("every manifest's metadata.namespace must be the request's team")
    for m in manifests:
        spec: dict[str, Any] = m["spec"] if isinstance(m.get("spec"), dict) else {}
        if (
            m["apiVersion"].startswith("kro.run/")
            and "environment" in spec
            and spec["environment"] != request.get("environment")
        ):
            raise GuardError(f"{m['kind']} {m['metadata']['name']}: spec.environment must be the request's environment")
    has_standard = all(_has_standard(m) for m in manifests)
    rows = []
    policies = {p["metadata"]["name"] for p in guard.load_policies()}
    for c in choices:
        url = c.get("url", "").strip()
        if c["source"] == "platform policy":
            if c.get("policy") not in policies:
                raise GuardError(f"choice {c['choice']!r}: a platform policy source names a policy from list_policies")
            rows.append(f"| {c['choice'].replace('|', '/')} | platform policy | `{c['policy']}` |")
            continue
        if c["source"] == "platform ecosystem":
            if c.get("component") not in ecosystem.ids():
                raise GuardError(
                    f"choice {c['choice']!r}: a platform ecosystem source names a component from list_components"
                )
            rows.append(f"| {c['choice'].replace('|', '/')} | platform ecosystem | `{c['component']}` |")
            continue
        if c["source"] == "official docs" and not docs.allowed(url):
            raise GuardError(f"choice {c['choice']!r}: official docs need an official URL (read_docs)")
        if c["source"] == "house standard" and not has_standard:
            raise GuardError(f"choice {c['choice']!r}: there is no house standard for these types; use another source")
        rows.append(f"| {c['choice'].replace('|', '/')} | {c['source']} | {f'[{url}]({url})' if url else ''} |")
    if not has_standard and not review_points:
        raise GuardError("no house standard for these types: list the points for the reviewer to check")
    origin = request["channel"] + (f" ({request['ticket']})" if request.get("ticket") else "")
    sections = (
        f"## Request\n\n{request['summary']}\n\n"
        f"Team `{request['team']}`, "
        + (f"environment `{request['environment']}`, " if request.get("environment") else "")
        + f"via {origin}, "
        "confirmed by the requester.\n\n"
        "## Choices and sources\n\n| Choice | Source | Reference |\n| --- | --- | --- |\n" + "\n".join(rows)
    )
    if review_points:
        sections += "\n\n## Points for the reviewer to check\n\n" + "\n".join(f"- [ ] {p}" for p in review_points)
    return has_standard, sections


def propose(
    manifests: list[dict[str, Any]],
    request: dict[str, Any],
    choices: list[dict[str, str]],
    review_points: list[str] | None = None,
    *,
    repo: str | None = None,
    token: str | None = None,
    base: str | None = None,
    client: httpx.Client | None = None,
    requester: authz.Requester | None = None,
) -> dict[str, Any]:
    """Check and open the draft PR. Raises GuardError before any HTTP call.

    With a requester (ADR-0007), the request's team must be one of theirs and each manifest records who asked.
    """
    files = guard.check(manifests)
    has_standard, sections = _check(request, manifests, choices, review_points or [])
    authz.check_team(requester, request["team"])
    labels = [] if has_standard else [NO_STANDARD]
    # Who asks is not part of the digest: the same manifests are one proposal.
    digest = hashlib.sha256(json.dumps(manifests, sort_keys=True).encode()).hexdigest()[:10]
    asked = "Requested by an unverified identity (authorization is off)."
    if requester:
        asked = f"Requested by `{requester['sub']}` (verified identity)."
        files = guard.check(
            [{**m, "metadata": {**m["metadata"], "annotations": _annotations(m, requester["sub"])}} for m in manifests]
        )
    repo = repo or getenv("GITOPS_REPO")
    token = token or getenv("GITOPS_TOKEN")
    base = base or getenv("GITOPS_BASE", "main")
    transport = getenv("GITOPS_TRANSPORT", "api")
    branch = f"adap/proposal-{digest}"
    kinds = ", ".join(sorted({f"{m['kind']} {m['metadata']['name']}" for m in manifests}))
    title = f"[ADAP] {kinds}"[:200]
    listed = "\n".join(f"- `{p}`" for p in files)
    body = (
        f"Proposal generated by the ADAP agent. **Review before approving**; Argo CD applies after the merge "
        f"(a repository request is carried out by the platform's automation).\n\n"
        f"Passed the guard: official schema of each type and the policies in `platform/policies/`.\n\n"
        f"{listed}\n\n{sections}\n\n{asked}\n"
    )
    requested_by = requester["sub"] if requester else None
    if not repo or not token:
        reason = "GITOPS_REPO or GITOPS_TOKEN missing"
        return {
            "simulated": True,
            "files": files,
            "labels": labels,
            "body": body,
            "requested_by": requested_by,
            "reason": reason,
        }
    if not REPO.match(repo):
        raise GuardError("GITOPS_REPO must be owner/repo")
    if transport not in TRANSPORTS:
        raise GuardError(f"GITOPS_TRANSPORT must be one of {', '.join(TRANSPORTS)}")
    gh = client or httpx.Client(base_url="https://api.github.com", timeout=30)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    def call(method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        response = gh.request(method, f"/repos/{repo}{path}", json=payload, headers=headers)
        if response.status_code == 422 and path == "/git/refs":
            raise GuardError(f"a proposal with these manifests is already open (branch {branch})")
        response.raise_for_status()
        return response.json()

    with gh:
        if transport == "git":
            url = getenv("GITOPS_GIT_URL") or f"https://github.com/{repo}.git"
            _push_git(url, str(base), branch, title, files)
        else:
            head = call("GET", f"/git/ref/heads/{base}")["object"]["sha"]
            base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
            tree = [{"path": p, "mode": "100644", "type": "blob", "content": c} for p, c in files.items()]
            tree_sha = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})["sha"]
            commit = call("POST", "/git/commits", {"message": title, "tree": tree_sha, "parents": [head]})["sha"]
            call("POST", "/git/refs", {"ref": f"refs/heads/{branch}", "sha": commit})
        pr = call("POST", "/pulls", {"title": title, "head": branch, "base": base, "body": body, "draft": True})
        result: dict[str, Any] = {
            "simulated": False,
            "pr": pr["html_url"],
            "branch": branch,
            "files": files,
            "labels": labels,
            "requested_by": requested_by,
        }
        try:
            if labels:
                call("POST", f"/issues/{pr['number']}/labels", {"labels": labels})
        except httpx.HTTPError as exc:  # the PR exists; a missing label must not hide it
            result["label_error"] = str(exc)
    return result
