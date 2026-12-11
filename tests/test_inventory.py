"""The GitOps repository is the catalog (ADR-0006): read-only inventory of delivered and pending resources."""

from typing import Any

import httpx
import pytest

from adap import inventory
from adap.guard import GuardError

TREE = [
    {"path": "README.md", "type": "blob"},
    {"path": "instances", "type": "tree"},
    {"path": "instances/payments/kro.run/akscluster-payments.yaml", "type": "blob"},
    {"path": "instances/payments/storage.azure.com/storageaccount-payments-logs.yaml", "type": "blob"},
    {"path": "instances/search/cache.azure.com/redis-search-cache.yaml", "type": "blob"},
    {"path": "instances/search/notes.txt", "type": "blob"},
]
PULLS = [
    {
        "number": 7,
        "html_url": "https://github.com/my-org/gitops/pull/7",
        "title": "[ADAP] Redis cart",
        "head": {"ref": "adap/proposal-abc"},
    },
    {
        "number": 8,
        "html_url": "https://github.com/my-org/gitops/pull/8",
        "title": "docs",
        "head": {"ref": "fix-readme"},
    },
]
FILES = {7: [{"filename": "instances/payments/cache.azure.com/redis-cart.yaml"}]}


def github_fake(calls: list[str]) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(f"{request.method} {request.url.path}")
        path = request.url.path
        if path.endswith("/git/trees/main"):
            return httpx.Response(200, json={"tree": TREE, "truncated": False})
        if path.endswith("/pulls"):
            return httpx.Response(200, json=PULLS)
        for number, files in FILES.items():
            if path.endswith(f"/pulls/{number}/files"):
                return httpx.Response(200, json=files)
        return httpx.Response(404)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


def read(calls: list[str], **filters: Any) -> dict:
    return inventory.instances(**filters, repo="my-org/gitops", token="t", base="main", client=github_fake(calls))


def test_paths_become_instances():
    found = read([])
    assert found["simulated"] is False and found["source"] == "my-org/gitops@main"
    assert {
        "team": "payments",
        "group": "storage.azure.com",
        "kind": "storageaccount",
        "name": "payments-logs",
        "path": "instances/payments/storage.azure.com/storageaccount-payments-logs.yaml",
    } in found["instances"]
    assert len(found["instances"]) == 3  # README, folders and non-manifest files are not instances


def test_filters_by_team_and_kind():
    assert {i["name"] for i in read([], team="payments")["instances"]} == {"payments", "payments-logs"}
    assert [i["name"] for i in read([], kind="Redis")["instances"]] == ["search-cache"]


def test_kind_filter_matches_part_of_the_kind():
    """A model asks for "StorageAccount" before it knows the golden path is StorageAccountRequest."""
    TREE.append({"path": "instances/payments/kro.run/storageaccountrequest-paylogs.yaml", "type": "blob"})
    try:
        names = {i["name"] for i in read([], team="payments", kind="StorageAccount")["instances"]}
    finally:
        TREE.pop()
    assert names == {"payments-logs", "paylogs"}


def test_open_adap_proposals_are_pending():
    pending = read([])["pending"]
    assert pending == [
        {
            "pr": 7,
            "url": "https://github.com/my-org/gitops/pull/7",
            "title": "[ADAP] Redis cart",
            "instances": [
                {
                    "team": "payments",
                    "group": "cache.azure.com",
                    "kind": "redis",
                    "name": "cart",
                    "path": "instances/payments/cache.azure.com/redis-cart.yaml",
                }
            ],
        }
    ]
    assert read([], team="search")["pending"] == []


def test_without_repo_or_token_nothing_is_called(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    calls: list[str] = []
    found = inventory.instances(client=github_fake(calls))
    assert found["simulated"] is True and found["instances"] == [] and found["pending"] == [] and found["reason"]
    assert calls == []


def test_refuses_a_malformed_repo():
    with pytest.raises(GuardError):
        inventory.instances(repo="not a repo", token="t", client=github_fake([]))


def test_only_reads():
    calls: list[str] = []
    read(calls)
    assert calls and all(c.startswith("GET ") for c in calls)


def test_a_verified_requester_only_sees_their_own_teams():
    """ADR-0007: with an identity, the inventory is the requester's teams and nothing else."""
    who = {"sub": "u1", "teams": ["search"]}
    found = read([], requester=who)
    assert {i["team"] for i in found["instances"]} == {"search"} and found["pending"] == []
    calls: list[str] = []
    with pytest.raises(GuardError, match="may not ask for team 'payments'"):
        read(calls, team="payments", requester=who)
    assert calls == []
