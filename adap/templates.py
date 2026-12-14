"""
Templates
=========

The organization's template repositories (ADR-0012): one per kind of code, each a GitHub
repository marked as template whose name starts with ADAP_TEMPLATE_PREFIX (default `template-`).
A RepositoryRequest names one by its kind, the name without the prefix. Only reads, with a token
that has Contents and Metadata read on ADAP_TEMPLATE_ORG.

Without ADAP_TEMPLATE_ORG and ADAP_TEMPLATE_TOKEN it answers from the generic templates in
`platform/repositories/templates/` (simulation), the same way the GitOps write simulates.
"""

from os import getenv
from pathlib import Path
from typing import Any

import httpx

from adap.schemas import ROOT

SIMULATION = ROOT / "platform" / "repositories" / "templates"
MAX_FILES = 300
MAX_PAGES = 10


class TemplateError(ValueError):
    """The name is not one of the organization's templates; the message lists the valid ones."""


def _config() -> tuple[str, str, str]:
    return (
        getenv("ADAP_TEMPLATE_ORG", ""),
        getenv("ADAP_TEMPLATE_TOKEN", ""),
        getenv("ADAP_TEMPLATE_PREFIX") or "template-",
    )


def _summary(readme: str) -> str:
    """The README's first paragraph that is not a heading."""
    for block in readme.split("\n\n"):
        text = " ".join(block.split())
        if text and not text.startswith("#"):
            return text[:300]
    return ""


def _simulated() -> dict[str, Path]:
    return {p.name: p for p in sorted(SIMULATION.iterdir()) if p.is_dir()}


def _client(client: httpx.Client | None, token: str) -> httpx.Client:
    gh = client or httpx.Client(base_url="https://api.github.com", timeout=30)
    gh.headers.update({"Authorization": f"Bearer {token}", "X-GitHub-Api-Version": "2022-11-28"})
    return gh


def _org_templates(gh: httpx.Client, org: str, prefix: str) -> tuple[dict[str, dict[str, Any]], bool]:
    """Kind -> repository, for the organization's repositories marked as template with the prefix,
    and whether the listing stopped at MAX_PAGES with more pages left."""
    found: dict[str, dict[str, Any]] = {}
    for page in range(1, MAX_PAGES + 1):
        response = gh.get(
            f"/orgs/{org}/repos",
            params={"type": "all", "per_page": 100, "page": page},
            headers={"Accept": "application/vnd.github+json"},
        )
        response.raise_for_status()
        repos = response.json()
        for repo in repos:
            if repo.get("is_template") and repo["name"].startswith(prefix) and len(repo["name"]) > len(prefix):
                found[repo["name"][len(prefix) :]] = repo
        if len(repos) < 100:
            return found, False
    return found, True


PARTIAL_LISTING = (
    f"the organization has more than {MAX_PAGES * 100} repositories; only the first {MAX_PAGES * 100} were read"
)


def listing(*, client: httpx.Client | None = None) -> dict[str, Any]:
    """The templates a RepositoryRequest may name, each with its description."""
    org, token, prefix = _config()
    if not org or not token:
        return {
            "simulated": True,
            "templates": [
                {"name": name, "description": _summary((path / "README.md").read_text())}
                for name, path in _simulated().items()
            ],
        }
    with _client(client, token) as gh:
        found, partial = _org_templates(gh, org, prefix)
    result: dict[str, Any] = {
        "simulated": False,
        "templates": [{"name": n, "description": r.get("description") or ""} for n, r in sorted(found.items())],
    }
    if partial:
        result["warning"] = PARTIAL_LISTING
    return result


def _unknown(name: str, valid: list[str]) -> TemplateError:
    return TemplateError(f"{name!r} is not one of the organization's templates; use one of: {', '.join(valid)}")


def _cut(files: list[str]) -> dict[str, Any]:
    if len(files) <= MAX_FILES:
        return {"files": files}
    return {
        "files": files[:MAX_FILES],
        "warning": f"the template has {len(files)} files; only the first 300 are listed",
    }


def read(name: str, *, client: httpx.Client | None = None) -> dict[str, Any]:
    """One template's README and its file paths. A name that is not a template is refused unread."""
    name = name.strip()
    org, token, prefix = _config()
    if not org or not token:
        local = _simulated()
        if name not in local:
            raise _unknown(name, list(local))
        root = local[name]
        files = sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())
        return {"simulated": True, "name": name, "readme": (root / "README.md").read_text(), **_cut(files)}
    with _client(client, token) as gh:
        found, partial = _org_templates(gh, org, prefix)
        if name not in found:
            error = _unknown(name, sorted(found))
            raise TemplateError(f"{error}; {PARTIAL_LISTING}") if partial else error
        repo = found[name]
        readme = gh.get(f"/repos/{org}/{repo['name']}/readme", headers={"Accept": "application/vnd.github.raw+json"})
        tree = gh.get(
            f"/repos/{org}/{repo['name']}/git/trees/{repo['default_branch']}",
            params={"recursive": 1},
            headers={"Accept": "application/vnd.github+json"},
        )
        tree.raise_for_status()
    files = [e["path"] for e in tree.json()["tree"] if e["type"] == "blob"]
    result = {"simulated": False, "name": name, "readme": readme.text if readme.is_success else "", **_cut(files)}
    warnings = [result.pop("warning")] if "warning" in result else []
    if not readme.is_success:
        warnings.append(f"the README could not be read (HTTP {readme.status_code}); judge the template by its files")
    if tree.json().get("truncated"):
        warnings.append("GitHub truncated the file tree; the list is partial")
    if warnings:
        result["warning"] = "; ".join(warnings)
    return result
