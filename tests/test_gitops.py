"""Locked output: the only write opens a draft PR, and only with valid input."""

import json

import httpx
import pytest

from adap import gitops
from adap.guard import GuardError


def github_fake(calls: list):
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content) if request.content else None
        calls.append((request.method, request.url.path, body))
        path = request.url.path
        if path.endswith("/git/ref/heads/main"):
            return httpx.Response(200, json={"object": {"sha": "base"}})
        if path.endswith("/git/commits/base"):
            return httpx.Response(200, json={"tree": {"sha": "tree0"}})
        if path.endswith("/git/trees"):
            return httpx.Response(201, json={"sha": "tree1"})
        if path.endswith("/git/commits"):
            return httpx.Response(201, json={"sha": "c1"})
        if path.endswith("/git/refs"):
            return httpx.Response(201, json={})
        if path.endswith("/pulls"):
            return httpx.Response(201, json={"html_url": "https://github.com/my-org/gitops/pull/1", "number": 1})
        return httpx.Response(404)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


SPEC = {
    "team": "team-a",
    "environment": "hml",
    "location": "brazilsouth",
    "nodeCount": 2,
    "vmSize": "Standard_D4s_v5",
}


def aks(**spec):
    return [
        {
            "apiVersion": "kro.run/v1alpha1",
            "kind": "AksCluster",
            "metadata": {"name": "payments", "namespace": "team-a"},
            "spec": {**SPEC, **spec},
        }
    ]


def test_opens_draft_pr_with_one_commit(monkeypatch):
    calls: list = []
    result = gitops.propose(
        aks(),
        "Team needs a cluster for hml.",
        repo="my-org/gitops",
        token="t",
        client=github_fake(calls),
    )
    assert result["pr"] == "https://github.com/my-org/gitops/pull/1"
    tree = next(body for method, path, body in calls if path.endswith("/git/trees"))
    assert [item["path"] for item in tree["tree"]] == list(result["files"])
    pr = next(body for method, path, body in calls if path.endswith("/pulls"))
    assert pr["draft"] is True and pr["base"] == "main" and pr["head"].startswith("adap/proposal-")
    assert [m for m, *_ in calls].count("POST") == 4


def test_invalid_input_never_reaches_github():
    calls: list = []
    with pytest.raises(GuardError):
        gitops.propose(
            aks(location="westeurope"),
            "x",
            repo="my-org/gitops",
            token="t",
            client=github_fake(calls),
        )
    assert calls == []


def test_requires_justification():
    with pytest.raises(GuardError, match="justification"):
        gitops.propose(aks(), "  ", repo="my-org/gitops", token="t", client=github_fake([]))


def test_without_credentials_is_a_simulation(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    result = gitops.propose(aks(), "Team needs a cluster.")
    assert result["simulated"] is True and result["files"]


def test_refuses_malformed_repo():
    with pytest.raises(GuardError, match="GITOPS_REPO"):
        gitops.propose(aks(), "x", repo="../../evil", token="t", client=github_fake([]))


def test_same_request_gives_same_branch():
    a: list = []
    b: list = []
    gitops.propose(aks(), "x", repo="my-org/gitops", token="t", client=github_fake(a))
    gitops.propose(aks(), "y", repo="my-org/gitops", token="t", client=github_fake(b))
    ref = [body["ref"] for _, path, body in a + b if path.endswith("/git/refs")]
    assert ref[0] == ref[1]
