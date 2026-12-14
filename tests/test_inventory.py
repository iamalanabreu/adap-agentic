"""The GitOps repository is the catalog (ADR-0006): read-only inventory of delivered and pending resources."""

import base64
import sys
from collections.abc import Iterator
from typing import Any

import httpx
import pytest
import yaml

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

GATEWAY_ID = (
    "/subscriptions/00000000-0000-0000-0000-000000000001/resourceGroups/rg-integration-brs-dev"
    "/providers/Microsoft.ApiManagement/service/apim-core-int-brs-dev-001"
)
# What a platform team has in the repository: one resource it shares, one it does not, one with a bad id.
PLATFORM = [
    {"path": "instances/platform/kro.run/apimservice-apim-core-int-brs-dev-001.yaml", "type": "blob", "sha": "gateway"},
    {"path": "instances/platform/storage.azure.com/storageaccount-platformstate.yaml", "type": "blob", "sha": "own"},
    {"path": "instances/platform/containerregistry.azure.com/registry-shared.yaml", "type": "blob", "sha": "bad-id"},
]
BLOBS = {
    "gateway": {"metadata": {"name": "apim-core-int-brs-dev-001", "annotations": {inventory.AZURE_ID: GATEWAY_ID}}},
    "own": {"metadata": {"name": "platformstate"}},
    "bad-id": {"metadata": {"name": "shared", "annotations": {inventory.AZURE_ID: "the registry, trust me"}}},
}
SHARED_GATEWAY = {
    "team": "platform",
    "group": "kro.run",
    "kind": "apimservice",
    "name": "apim-core-int-brs-dev-001",
    "path": "instances/platform/kro.run/apimservice-apim-core-int-brs-dev-001.yaml",
    "shared": True,
    "azure_id": GATEWAY_ID,
}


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
        for sha, manifest in BLOBS.items():
            if path.endswith(f"/git/blobs/{sha}"):
                content = base64.b64encode(yaml.safe_dump(manifest).encode()).decode()
                return httpx.Response(200, json={"content": content, "encoding": "base64"})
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


@pytest.fixture
def platform(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """A repository where the platform team has resources, and an ADAP told that team shares."""
    monkeypatch.setenv("ADAP_SHARED_TEAMS", "platform")
    TREE.extend(PLATFORM)
    yield
    del TREE[-len(PLATFORM) :]


SEARCH = {"sub": "u1", "teams": ["search"]}


def test_what_the_platform_shares_is_listed_for_every_requester_with_its_azure_id(platform):
    """ADR-0010: shared = the owner is a shared team and the manifest carries a well-formed Azure id."""
    found = read([], requester=SEARCH)
    assert {i["team"] for i in found["instances"]} == {"search", "platform"}
    assert [i for i in found["instances"] if i["team"] == "platform"] == [SHARED_GATEWAY]


def test_a_shared_team_can_be_asked_for_and_shows_only_what_it_shares(platform):
    assert read([], team="platform", requester=SEARCH)["instances"] == [SHARED_GATEWAY]
    assert read([], team="platform", kind="storage", requester=SEARCH)["instances"] == []


def test_the_owning_team_sees_all_of_its_own_with_the_shared_ones_marked(platform):
    found = read([], requester={"sub": "u2", "teams": ["platform"]})["instances"]
    assert {i["name"] for i in found} == {"apim-core-int-brs-dev-001", "platformstate", "shared"}
    assert [i for i in found if i.get("shared")] == [SHARED_GATEWAY]


def test_a_team_that_is_not_shared_stays_hidden_even_with_the_annotation(platform, monkeypatch):
    monkeypatch.setenv("ADAP_SHARED_TEAMS", "network, security")
    calls: list[str] = []
    assert {i["team"] for i in read(calls, requester=SEARCH)["instances"]} == {"search"}
    assert not [c for c in calls if "/git/blobs/" in c]
    with pytest.raises(GuardError, match="may not ask for team 'platform'"):
        read([], team="platform", requester=SEARCH)


def test_what_a_shared_team_still_waits_for_is_not_shown(platform, monkeypatch):
    monkeypatch.setitem(
        FILES, 7, [{"filename": "instances/platform/kro.run/apimservice-apim-core-ext-brs-dev-001.yaml"}]
    )
    assert read([], requester=SEARCH)["pending"] == []


def test_without_shared_teams_no_manifest_is_read(monkeypatch):
    monkeypatch.delenv("ADAP_SHARED_TEAMS", raising=False)
    calls: list[str] = []
    read(calls)
    assert not [c for c in calls if "/git/blobs/" in c]


def test_only_the_manifests_the_filter_asks_for_are_read(platform):
    calls: list[str] = []
    read(calls, kind="redis", requester=SEARCH)
    assert not [c for c in calls if "/git/blobs/" in c]
    read(calls, kind="apimservice", requester=SEARCH)
    assert [c for c in calls if "/git/blobs/" in c] == ["GET /repos/my-org/gitops/git/blobs/gateway"]


def test_reading_what_is_shared_only_reads(platform):
    calls: list[str] = []
    read(calls, requester=SEARCH)
    assert any("/git/blobs/" in c for c in calls) and all(c.startswith("GET ") for c in calls)


def test_too_many_shared_manifests_are_cut_with_a_warning(platform, monkeypatch):
    monkeypatch.setattr(inventory, "MAX_SHARED", 1)
    found = read([], requester=SEARCH)
    assert any("shared" in w for w in found["warnings"])


def test_repository_requests_are_in_the_catalog():
    TREE.append({"path": "requests/repositories/payments/orders-api.yaml", "type": "blob"})
    try:
        found = read([], team="payments", kind="repositoryrequest")["instances"]
    finally:
        TREE.pop()
    assert found == [
        {
            "team": "payments",
            "group": "adap.io",
            "kind": "repositoryrequest",
            "name": "orders-api",
            "path": "requests/repositories/payments/orders-api.yaml",
        }
    ]


WORKLOADS = [
    {"path": "workloads/dev/sales/orders-api.yaml", "type": "blob"},
    {"path": "workloads/prd/sales/orders-api.yaml", "type": "blob"},
    {"path": "workloads/dev/search/indexer.yaml", "type": "blob"},
    {"path": "workloads/dev/sales/notes.txt", "type": "blob"},
]


def test_workloads_are_listed_per_environment_for_their_team_only(monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], "TREE", TREE + WORKLOADS)
    found = read([], requester={"sub": "u1", "teams": ["sales"]})["instances"]
    assert found == [
        {
            "team": "sales",
            "group": "kro.run",
            "kind": "workload",
            "name": "orders-api",
            "environment": "dev",
            "path": "workloads/dev/sales/orders-api.yaml",
        },
        {
            "team": "sales",
            "group": "kro.run",
            "kind": "workload",
            "name": "orders-api",
            "environment": "prd",
            "path": "workloads/prd/sales/orders-api.yaml",
        },
    ]
    assert [i["name"] for i in read([], kind="workload")["instances"]] == ["orders-api", "orders-api", "indexer"]


def test_a_workload_of_a_shared_team_is_never_read_as_shared(platform, monkeypatch):
    """ADR-0010 covers resources other teams point at; a workload is not one, so its file is not even read."""
    monkeypatch.setattr(
        sys.modules[__name__],
        "TREE",
        TREE + [{"path": "workloads/dev/platform/gateway.yaml", "type": "blob", "sha": "gateway"}],
    )
    calls: list[str] = []
    found = read(calls, requester=SEARCH)["instances"]
    assert "workloads/dev/platform/gateway.yaml" not in [i["path"] for i in found]
    assert sum("/git/blobs/gateway" in c for c in calls) == 1  # the gateway manifest under instances/ only


def test_a_workload_comes_with_its_current_spec_so_a_new_version_keeps_the_rest(monkeypatch):
    """ADR-0013: a new version is the same file with another image; the agent can only keep what it can read."""
    spec = {"team": "sales", "environment": "dev", "image": "registry.example.com/orders-api:1.4.2", "port": 8080}
    manifest = {"apiVersion": "kro.run/v1alpha1", "kind": "Workload", "metadata": {"name": "orders-api"}, "spec": spec}
    monkeypatch.setitem(BLOBS, "orders", manifest)
    monkeypatch.setitem(BLOBS, "indexer", {**manifest, "spec": {**spec, "team": "search"}})
    monkeypatch.setattr(
        sys.modules[__name__],
        "TREE",
        TREE
        + [
            {"path": "workloads/dev/sales/orders-api.yaml", "type": "blob", "sha": "orders"},
            {"path": "workloads/dev/search/indexer.yaml", "type": "blob", "sha": "indexer"},
        ],
    )
    calls: list[str] = []
    found = read(calls, requester={"sub": "u1", "teams": ["sales"]})["instances"]
    assert [i.get("spec") for i in found if i["kind"] == "workload"] == [spec]
    assert not any("/git/blobs/indexer" in c for c in calls)  # another team's workload is never read


def test_a_workload_file_that_is_not_a_mapping_gives_no_spec(monkeypatch):
    monkeypatch.setitem(BLOBS, "broken", ["not", "a", "manifest"])
    monkeypatch.setattr(
        sys.modules[__name__],
        "TREE",
        TREE + [{"path": "workloads/dev/sales/orders-api.yaml", "type": "blob", "sha": "broken"}],
    )
    found = read([], requester={"sub": "u1", "teams": ["sales"]})["instances"]
    assert [i for i in found if i["kind"] == "workload"][0].get("spec") is None
