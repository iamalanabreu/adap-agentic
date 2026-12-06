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
        if path.endswith("/issues/1/labels"):
            return httpx.Response(200, json=[])
        return httpx.Response(404)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


SPEC = {
    "team": "team-a",
    "environment": "hml",
    "location": "brazilsouth",
    "nodeCount": 2,
    "vmSize": "Standard_D4s_v5",
}


CHOICES = [{"choice": "2 nodes in hml", "source": "house standard"}]


def req(team="team-a", **extra):
    return {
        "summary": "Team needs a cluster for hml.",
        "team": team,
        "environment": "hml",
        "channel": "chat",
        "confirmed": True,
        **extra,
    }


DOCS = "https://learn.microsoft.com/en-us/azure/storage/common/storage-private-endpoints"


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
        req(),
        CHOICES,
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
            req(),
            CHOICES,
            repo="my-org/gitops",
            token="t",
            client=github_fake(calls),
        )
    assert calls == []


@pytest.mark.parametrize(
    ("request_", "error"),
    [
        (req(summary="  "), "summary"),
        (req(confirmed=False), "confirmed"),
        (req(channel="email"), "channel"),
        (req(extra="x"), "Additional properties"),
        (req(team="other-team"), "namespace must be the request's team"),
    ],
)
def test_request_follows_the_contract(request_, error):
    with pytest.raises(GuardError, match=error):
        gitops.propose(aks(), request_, CHOICES, repo="my-org/gitops", token="t", client=github_fake([]))


def test_without_credentials_is_a_simulation(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    result = gitops.propose(aks(), req(), CHOICES)
    assert result["simulated"] is True and result["files"]


def test_refuses_malformed_repo():
    with pytest.raises(GuardError, match="GITOPS_REPO"):
        gitops.propose(aks(), req(), CHOICES, repo="../../evil", token="t", client=github_fake([]))


def test_same_request_gives_same_branch():
    a: list = []
    b: list = []
    gitops.propose(aks(), req(), CHOICES, repo="my-org/gitops", token="t", client=github_fake(a))
    gitops.propose(aks(), req(summary="other words"), CHOICES, repo="my-org/gitops", token="t", client=github_fake(b))
    ref = [body["ref"] for _, path, body in a + b if path.endswith("/git/refs")]
    assert ref[0] == ref[1]


RG = {
    "apiVersion": "resources.azure.com/v1api20200601",
    "kind": "ResourceGroup",
    "metadata": {"name": "finance-hml", "namespace": "finance"},
    "spec": {"location": "brazilsouth", "tags": {"team": "finance", "environment": "hml"}},
}


def test_body_lists_each_choice_with_its_source(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    result = gitops.propose(aks(), req(), CHOICES)
    assert result["labels"] == [] and "| 2 nodes in hml | house standard |" in result["body"]
    assert "## Request" in result["body"] and "Team `team-a`, environment `hml`, via chat" in result["body"]


def test_without_house_standard_gets_label_and_reviewer_points():
    calls: list = []
    choices = [{"choice": "ZRS redundancy", "source": "official docs", "url": DOCS}]
    with pytest.raises(GuardError, match="points for the reviewer"):
        gitops.propose([RG], req("finance"), choices, [], repo="my-org/gitops", token="t", client=github_fake(calls))
    result = gitops.propose(
        [RG],
        req("finance"),
        choices,
        ["Role assignment for the app"],
        repo="my-org/gitops",
        token="t",
        client=github_fake(calls),
    )
    assert result["labels"] == ["adap/no-standard"]
    assert ("POST", "/repos/my-org/gitops/issues/1/labels", {"labels": ["adap/no-standard"]}) in calls
    pr = next(body for method, path, body in calls if path.endswith("/pulls"))
    assert DOCS in pr["body"] and "- [ ] Role assignment for the app" in pr["body"]


@pytest.mark.parametrize(
    ("choices", "error"),
    [
        ([], "choices"),
        ([{"choice": "x", "source": "my memory"}], "is not one of"),
        ([{"choice": "x", "source": "official docs", "url": "https://example.com/blog"}], "official URL"),
        ([{"choice": "x", "source": "house standard"}], "no house standard"),
    ],
)
def test_refuses_choices_without_a_valid_source(choices, error):
    with pytest.raises(GuardError, match=error):
        gitops.propose(
            [RG], req("finance"), choices, ["check"], repo="my-org/gitops", token="t", client=github_fake([])
        )
