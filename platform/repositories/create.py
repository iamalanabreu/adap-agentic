"""
Carry out merged repository requests (ADR-0012)
===============================================

Runs in the GitOps repository's workflow (`workflow.yaml`), after a human merged a pull request
that adds or changes a file under `requests/repositories/<team>/<name>.yaml`. For each such file:
validate it against ADAP's contract, check that the template and the team exist, then create the
repository from the organization's template (always private), mark it with the topics `adap` and
`team-<team>`, and give the team `push`. Nothing is written before every check passed. It never
deletes, renames or changes a repository it did not create.

    python create.py <before-sha> <after-sha>   # from the GitOps repository's root
"""

import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import httpx
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # ADAP's checkout: one copy of the contract
from adap import contracts  # noqa: E402

FOLDER = "requests/repositories"
FILE = re.compile(r"^requests/repositories/([^/]+)/([^/]+)\.yaml$")
ZERO = "0" * 40


def changed(before: str, after: str, root: Path) -> list[Path]:
    """Request files added or changed between two commits; every request file when there is no `before`.

    A deleted file is not selected. A renamed file counts as a new file at its new path: git's rename
    detection would also pair a deleted request with an unrelated new one that looks alike and skip it.
    A plain move then fails on its path; a new name is a new request. Nothing is ever deleted or renamed.
    A `before` the clone does not have (after a force-push) also selects every request file: carrying out
    a request twice only completes it or refuses it.
    """

    def git(*args: str) -> list[str]:
        out = subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout
        return [line for line in out.splitlines() if line]

    def known(commit: str) -> bool:
        found = subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=root, capture_output=True)
        return found.returncode == 0

    if not before or set(before) == {"0"} or not known(before):
        names = git("ls-tree", "-r", "--name-only", after, "--", FOLDER)
    else:
        names = git("diff", "--name-only", "--no-renames", "--diff-filter=AM", before, after, "--", FOLDER)
    return sorted(Path(n) for n in names if FILE.match(n))


def _result(path: Path, repository: str, outcome: str, reason: str = "") -> dict[str, Any]:
    return {"path": str(path), "repository": repository, "outcome": outcome, "reason": reason}


def _exists(response: httpx.Response) -> bool:
    if response.status_code == 404:
        return False
    response.raise_for_status()
    return True


def apply(
    path: Path,
    root: Path,
    org: str,
    client: httpx.Client,
    template_prefix: str = "template-",
    team_prefix: str = "",
) -> dict[str, Any]:
    """Carry out one request file. Returns its outcome: created, completed or failed (with the reason)."""
    try:
        request = yaml.safe_load((root / path).read_text())
    except (OSError, yaml.YAMLError) as exc:
        return _result(path, "", "failed", f"{path}: cannot be read: {exc}")
    problems = contracts.errors("repository-request", request)
    if problems:
        return _result(path, "", "failed", f"{path}: breaks the contract: {'; '.join(problems)}")
    name, team = request["metadata"]["name"], request["metadata"]["namespace"]
    if str(path) != f"{FOLDER}/{team}/{name}.yaml":
        return _result(path, "", "failed", f"{path}: must be {FOLDER}/{team}/{name}.yaml, as its content says")
    repository, template, slug = f"{org}/{name}", f"{template_prefix}{request['spec']['template']}", team_prefix + team
    topics = ["adap", f"team-{team}"]
    try:
        found = client.get(f"/repos/{org}/{template}")
        if not _exists(found) or not found.json().get("is_template"):
            return _result(path, repository, "failed", f"{org}/{template} is not a template repository")
        if not _exists(client.get(f"/orgs/{org}/teams/{slug}")):
            return _result(path, repository, "failed", f"team {slug} does not exist in {org}")
        current = client.get(f"/repos/{org}/{name}")
        if _exists(current):
            # Topics are a claim any repository admin can make; the template it came from narrows it.
            source = (current.json().get("template_repository") or {}).get("full_name") or "no template"
            if not set(topics) <= set(current.json().get("topics") or []):
                return _result(
                    path, repository, "failed", f"collision: {repository} exists and ADAP did not create it for {team}"
                )
            if source.lower() != f"{org}/{template}".lower():
                reason = (
                    f"{repository} has the topics for {team} but was generated from {source}, not {org}/{template}; "
                    "changing a repository's template is not a request"
                )
                return _result(path, repository, "failed", reason)
            outcome = "completed"
        else:
            client.post(
                f"/repos/{org}/{template}/generate",
                json={"owner": org, "name": name, "description": request["spec"]["description"], "private": True},
            ).raise_for_status()
            client.put(f"/repos/{org}/{name}/topics", json={"names": topics}).raise_for_status()
            outcome = "created"
        client.put(f"/orgs/{org}/teams/{slug}/repos/{org}/{name}", json={"permission": "push"}).raise_for_status()
    except httpx.HTTPError as exc:
        return _result(path, repository, "failed", f"GitHub refused or failed: {exc}")
    return _result(path, repository, outcome)


def last_commit(path: Path, root: Path) -> str:
    """The commit that last changed a request file: the one its outcome is recorded on, and the one the tool reads."""
    out = subprocess.run(
        ["git", "log", "-1", "--format=%H", "--", str(path)], cwd=root, check=True, capture_output=True, text=True
    )
    return out.stdout.strip()


def record(client: httpx.Client, repository: str, sha: str, result: dict[str, Any]) -> None:
    """Record a request's outcome as a commit status of the GitOps repository, where the agent reads it.

    `created` and `completed` are `success`; `failed` is `failure`, with the reason. A re-run writes the
    newest status of the same context on the same commit. A status that cannot be written raises.
    """
    name = Path(result["path"]).stem
    ok = result["outcome"] != "failed"
    body = {
        "context": f"adap/repository/{name}",
        "state": "success" if ok else "failure",
        "description": (result["reason"] or result["outcome"])[:140],
    }
    if ok:
        body["target_url"] = f"https://github.com/{result['repository']}"
    client.post(f"/repos/{repository}/statuses/{sha}", json=body).raise_for_status()


def _client(token: str) -> httpx.Client:
    return httpx.Client(
        base_url=os.getenv("GITHUB_API_URL", "https://api.github.com"),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=60,
    )


def main(argv: list[str]) -> int:
    before = argv[1] if len(argv) > 1 else ""
    after = argv[2] if len(argv) > 2 and argv[2] else "HEAD"
    root = Path.cwd()
    org = os.environ["GITHUB_REPOSITORY_OWNER"]
    with _client(os.environ["GH_TOKEN"]) as client:
        results = [
            apply(
                path,
                root,
                org,
                client,
                template_prefix=os.getenv("ADAP_TEMPLATE_PREFIX") or "template-",
                team_prefix=os.getenv("ADAP_TEAM_PREFIX", ""),
            )
            for path in changed(before, after, root)
        ]
    with _client(os.environ["STATUS_TOKEN"]) as statuses:  # the workflow's own token: only this repository
        for r in results:
            record(statuses, os.environ["GITHUB_REPOSITORY"], last_commit(Path(r["path"]), root), r)
    lines = ["| Request | Repository | Outcome | Reason |", "| --- | --- | --- | --- |"]
    lines += [
        f"| `{r['path']}` | {r['repository']} | {r['outcome']} | {r['reason'].replace('|', '/')} |" for r in results
    ]
    report = "\n".join(lines if results else ["No repository request changed."]) + "\n"
    print(report)
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with open(summary, "a") as out:
            out.write("## Repository requests\n\n" + report)
    return 1 if any(r["outcome"] == "failed" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
