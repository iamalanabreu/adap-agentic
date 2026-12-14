"""Where a request is: the proposal layer (GitHub pull request) and the stage computed from it."""

import copy
from typing import Any

import httpx
import pytest

from adap import authz, inventory, status
from adap.guard import GuardError

CARTS = "instances/sales/storage.azure.com/storageaccount-carts.yaml"
BILLING = "workloads/dev/sales/billing.yaml"
ORDERS = "workloads/dev/sales/orders-api.yaml"
SESSIONS = "instances/sales/cache.azure.com/redis-sessions.yaml"
REPO_REQUEST = "requests/repositories/sales/orders-web.yaml"


def pull(number: int, head: str, merged_at: str | None = None) -> dict[str, Any]:
    return {
        "number": number,
        "html_url": f"https://github.com/my-org/gitops/pull/{number}",
        "draft": False,
        "merged_at": merged_at,
        "head": {"ref": head},
    }


BASE: dict[str, Any] = {
    "tree": [
        {"path": "README.md", "type": "blob"},
        {"path": CARTS, "type": "blob"},
        {"path": BILLING, "type": "blob"},
        {"path": REPO_REQUEST, "type": "blob"},
        {"path": "instances/payments/storage.azure.com/storageaccount-paylogs.yaml", "type": "blob"},
    ],
    "truncated": False,
    "open": [
        pull(40, "adap/proposal-orders"),
        pull(41, "adap/proposal-billing"),
        pull(42, "fix-readme"),  # not an ADAP proposal: never read
    ],
    "closed": [
        pull(50, "adap/proposal-sessions"),
        pull(51, "adap/proposal-carts-old"),  # its path is on the base branch
        pull(52, "adap/proposal-orders-old"),  # its path is in an open proposal
        pull(53, "adap/proposal-merged", merged_at="2026-12-01T00:00:00Z"),
    ],
    "files": {
        40: [ORDERS],
        41: [BILLING],
        42: [ORDERS],
        50: [SESSIONS],
        51: [CARTS],
        52: [ORDERS],
        53: [SESSIONS],
    },
    "reviews": {},
    "comments": {},
    "commits": {CARTS: "abc123", BILLING: "abc123", REPO_REQUEST: "def456"},
    "pulls_of": {"abc123": [pull(31, "adap/proposal-carts", merged_at="2026-12-14T12:00:00Z")]},
    "statuses": {},
}
STATE: dict[str, Any] = {}


@pytest.fixture(autouse=True)
def repository() -> None:
    STATE.clear()
    STATE.update(copy.deepcopy(BASE))


def github_fake(calls: list[str]) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(f"{request.method} {request.url.path}")
        path = request.url.path.removeprefix("/repos/my-org/gitops")
        params = request.url.params
        parts = path.strip("/").split("/")
        if path == "/git/trees/main":
            return httpx.Response(200, json={"tree": STATE["tree"], "truncated": STATE["truncated"]})
        if path == "/pulls":
            pulls = STATE[params["state"]]
            return httpx.Response(200, json=pulls[: int(params.get("per_page", 30))])
        if parts[0] == "pulls" and len(parts) == 3:
            number, what = int(parts[1]), parts[2]
            if what == "files":
                return httpx.Response(200, json=[{"filename": f} for f in STATE["files"].get(number, [])])
            if what in ("reviews", "comments"):
                return httpx.Response(200, json=STATE[what].get(number, []))
        if path == "/commits":
            sha = STATE["commits"].get(params["path"])
            assert params["sha"] == "main" and params["per_page"] == "1"
            return httpx.Response(200, json=[{"sha": sha}] if sha else [])
        if parts[0] == "commits" and len(parts) == 3 and parts[2] == "pulls":
            found = STATE["pulls_of"].get(parts[1], [])
            if isinstance(found, int):
                return httpx.Response(found, json={"message": "Resource not accessible by integration"})
            return httpx.Response(200, json=found)
        if parts[0] == "commits" and len(parts) == 3 and parts[2] == "statuses":
            return httpx.Response(200, json=STATE["statuses"].get(parts[1], []))
        return httpx.Response(404)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


SALES: authz.Requester = {"sub": "u1", "teams": ["sales"]}


def read(calls, **kw):
    return status.status(**kw, repo="my-org/gitops", token="t", base="main", client=github_fake(calls))


def review(user: str, state: str, at: str, body: str = "") -> dict[str, Any]:
    return {"user": {"login": user}, "state": state, "body": body, "submitted_at": at}


def comment(user: str, at: str, body: str) -> dict[str, Any]:
    return {"user": {"login": user}, "body": body, "created_at": at}


def test_another_teams_request_is_refused_before_any_call():
    calls: list[str] = []
    with pytest.raises(GuardError, match="may not ask for team"):
        read(calls, team="payments", name="paylogs", requester=SALES)
    assert calls == []


def test_an_open_proposal_waits_for_review():
    (found,) = read([], team="sales", name="orders-api", requester=SALES)["requests"]
    assert found["stage"] == "waiting-review" and found["proposal"]["state"] == "open"
    assert found["path"] == "workloads/dev/sales/orders-api.yaml" and found["environment"] == "dev"
    assert found["proposal"] == {
        "state": "open",
        "pr": 40,
        "url": "https://github.com/my-org/gitops/pull/40",
        "draft": False,
        "review": "none",
        "reviewer_comments": [],
    }
    assert found["team"] == "sales" and found["kind"] == "workload" and found["name"] == "orders-api"
    assert found["delivery"] == {"configured": False} and found["readiness"] == {"configured": False}


def test_the_latest_review_of_each_reviewer_decides(monkeypatch):
    # reviewer a: CHANGES_REQUESTED then APPROVED; reviewer b: CHANGES_REQUESTED
    monkeypatch.setitem(
        STATE["reviews"],
        40,
        [
            review("a", "CHANGES_REQUESTED", "2026-12-14T10:00:00Z"),
            review("a", "APPROVED", "2026-12-14T11:00:00Z"),
            review("c", "COMMENTED", "2026-12-14T11:30:00Z"),
            review("b", "CHANGES_REQUESTED", "2026-12-14T12:00:00Z", "Use ZRS."),
        ],
    )
    (found,) = read([], team="sales", name="orders-api", requester=SALES)["requests"]
    assert found["stage"] == "changes-requested"
    assert found["proposal"]["reviewer_comments"][0] == {"author": "b", "text": "Use ZRS."}
    assert found["proposal"]["review"] == "changes_requested"


def test_an_approval_that_replaces_a_change_request_is_approved(monkeypatch):
    monkeypatch.setitem(
        STATE["reviews"],
        40,
        [
            review("a", "CHANGES_REQUESTED", "2026-12-14T10:00:00Z"),
            review("a", "APPROVED", "2026-12-14T11:00:00Z"),
            review("b", "CHANGES_REQUESTED", "2026-12-14T11:10:00Z"),
            review("b", "DISMISSED", "2026-12-14T11:20:00Z"),
        ],
    )
    (found,) = read([], team="sales", name="orders-api", requester=SALES)["requests"]
    assert found["stage"] == "approved" and found["proposal"]["review"] == "approved"


def test_comments_are_cut_and_capped(monkeypatch):
    # 12 comments, one of 2000 characters
    notes = [comment("b", f"2026-12-14T10:{minute:02d}:00Z", f"note {minute}") for minute in range(11)]
    notes.append(comment("a", "2026-12-14T11:00:00Z", "x" * 2000))
    monkeypatch.setitem(STATE["comments"], 40, notes)
    (found,) = read([], team="sales", name="orders-api", requester=SALES)["requests"]
    comments = found["proposal"]["reviewer_comments"]
    assert len(comments) == status.MAX_COMMENTS and max(len(c["text"]) for c in comments) == status.MAX_TEXT
    assert comments[0]["author"] == "a" and comments[1]["text"] == "note 10"  # newest first


def test_a_merged_file_names_its_pull_request():
    (found,) = read([], team="sales", name="carts", requester=SALES)["requests"]
    assert found["stage"] == "merged"
    assert found["proposal"] == {
        "state": "merged",
        "commit": "abc123",
        "pr": 31,
        "url": "https://github.com/my-org/gitops/pull/31",
        "merged_at": "2026-12-14T12:00:00Z",
    }
    assert "environment" not in found and found["kind"] == "storageaccount"


def test_a_file_committed_without_a_pull_request_is_merged_by_its_commit(monkeypatch):
    monkeypatch.setitem(STATE["pulls_of"], "abc123", [])
    (found,) = read([], team="sales", name="carts", requester=SALES)["requests"]
    assert found["stage"] == "merged"
    assert found["proposal"] == {"state": "merged", "commit": "abc123"}


def test_a_pull_request_lookup_that_is_refused_keeps_the_commit(monkeypatch):
    monkeypatch.setitem(STATE["pulls_of"], "abc123", 403)
    (found,) = read([], team="sales", name="carts", requester=SALES)["requests"]
    assert found["stage"] == "merged" and found["proposal"] == {"state": "merged", "commit": "abc123"}


def test_a_new_version_gives_the_merged_file_and_the_open_proposal():
    found = read([], team="sales", name="billing", requester=SALES)["requests"]
    assert [r["stage"] for r in found] == ["merged", "waiting-review"]
    assert [r["proposal"].get("pr") for r in found] == [31, 41]


def test_a_closed_proposal_shows_only_when_nothing_else_holds_the_path():
    (found,) = read([], team="sales", name="sessions", requester=SALES)["requests"]
    assert found["stage"] == "closed"
    assert found["proposal"] == {
        "state": "closed",
        "pr": 50,
        "url": "https://github.com/my-org/gitops/pull/50",
        "reviewer_comments": [],
    }
    assert [r["stage"] for r in read([], team="sales", name="carts", requester=SALES)["requests"]] == ["merged"]
    orders = read([], team="sales", name="orders-api", requester=SALES)["requests"]
    assert [r["stage"] for r in orders] == ["waiting-review"]


def test_only_the_last_closed_proposals_are_read(monkeypatch):
    monkeypatch.setitem(STATE, "closed", [pull(n, f"adap/proposal-{n}") for n in range(100, 100 + 40)])
    calls: list[str] = []
    read(calls, team="sales", name="sessions", requester=SALES)
    assert sum(c.endswith("/files") for c in calls) == 2 + status.MAX_CLOSED  # 40 and 41 open, then the closed


def test_a_truncated_tree_says_the_answer_may_be_incomplete(monkeypatch):
    monkeypatch.setitem(STATE, "truncated", True)
    found = read([], team="sales", name="carts", requester=SALES)
    assert inventory.TRUNCATED in found["warnings"]
    found = read([], team="sales", name="nope", requester=SALES)
    assert inventory.TRUNCATED in found["warnings"] and found["stage"] == "not-found"


def test_one_name_in_two_environments_gives_two_statuses(monkeypatch):
    STATE["tree"].append({"path": "workloads/prd/sales/orders-api.yaml", "type": "blob"})
    monkeypatch.setitem(STATE["commits"], "workloads/prd/sales/orders-api.yaml", "abc123")
    found = read([], team="sales", name="orders-api", requester=SALES)["requests"]
    assert [(r["environment"], r["stage"]) for r in found] == [("prd", "merged"), ("dev", "waiting-review")]
    (dev,) = read([], team="sales", name="orders-api", environment="dev", requester=SALES)["requests"]
    assert dev["path"] == ORDERS
    assert read([], team="sales", name="orders-api", kind="storage", requester=SALES)["requests"] == []


def test_past_the_limit_a_warning_says_so():
    for index in range(status.MAX_MATCHES + 2):
        STATE["tree"].append({"path": f"workloads/env{index}/sales/orders-api.yaml", "type": "blob"})
    calls: list[str] = []
    found = read(calls, team="sales", name="orders-api", requester=SALES)
    total = status.MAX_MATCHES + 3  # seven on the base branch and one open proposal
    assert len(found["requests"]) == status.MAX_MATCHES
    assert f"only the first {status.MAX_MATCHES} of {total} requests" in " ".join(found["warnings"])
    assert sum(c.endswith("/commits") for c in calls) == status.MAX_MATCHES  # nothing read past the limit


def test_nothing_found():
    assert read([], team="sales", name="nope", requester=SALES) == {
        "simulated": False,
        "source": "my-org/gitops@main",
        "requests": [],
        "warnings": [],
        "stage": "not-found",
    }


def test_without_credentials_it_simulates_and_calls_nothing(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    calls: list[str] = []
    found = status.status(team="sales", name="orders-api", client=github_fake(calls), requester=SALES)
    assert found == {"simulated": True, "requests": [], "reason": "GITOPS_REPO or GITOPS_TOKEN missing"}
    assert calls == []


def test_refuses_a_malformed_repo():
    with pytest.raises(GuardError):
        status.status(team="sales", name="orders-api", repo="not a repo", token="t", client=github_fake([]))


def test_only_reads():
    calls: list[str] = []
    read(calls, team="sales", name="billing", requester=SALES)
    assert calls and all(c.startswith("GET ") for c in calls)


def outcome(state: str, description: str, at: str = "2026-12-14T13:00:00Z", name: str = "orders-web") -> dict[str, Any]:
    return {
        "context": f"adap/repository/{name}",
        "state": state,
        "description": description,
        "target_url": f"https://github.com/my-org/{name}" if state == "success" else None,
        "created_at": at,
    }


def repository_request() -> dict[str, Any]:
    (found,) = read([], team="sales", name="orders-web", requester=SALES)["requests"]
    return found


def test_a_repository_request_is_ready_when_the_automation_says_created(monkeypatch):
    monkeypatch.setitem(STATE["statuses"], "def456", [outcome("success", "created")])
    found = repository_request()
    assert found["kind"] == "repositoryrequest" and found["stage"] == "ready"
    assert found["automation"] == {
        "state": "success",
        "description": "created",
        "url": "https://github.com/my-org/orders-web",
    }
    assert found["delivery"] == {"applies": False} and found["readiness"] == {"applies": False}


def test_a_repository_request_failed_with_the_automations_reason(monkeypatch):
    statuses = [outcome("failure", "collision: my-org/orders-web exists"), outcome("success", "created", "2026-12-01")]
    monkeypatch.setitem(STATE["statuses"], "def456", statuses)  # newest first, as GitHub sends them
    found = repository_request()
    assert found["stage"] == "failed" and found["automation"]["description"] == "collision: my-org/orders-web exists"
    assert found["automation"]["url"] is None


def test_the_error_state_of_a_status_is_a_failure(monkeypatch):
    monkeypatch.setitem(STATE["statuses"], "def456", [outcome("error", "the run broke")])
    assert repository_request()["stage"] == "failed"


def test_a_merged_repository_request_not_carried_out_yet_is_merged(monkeypatch):
    other = [outcome("success", "created", name="another-repo")]  # another request's status on the same commit
    monkeypatch.setitem(STATE["statuses"], "def456", other)
    found = repository_request()
    assert found["stage"] == "merged" and found["automation"] is None
    monkeypatch.setitem(STATE["statuses"], "def456", [outcome("pending", "running")])
    found = repository_request()
    assert found["stage"] == "merged" and found["automation"]["state"] == "pending"
    assert found["delivery"] == {"applies": False}


def test_only_a_repository_request_reads_commit_statuses():
    calls: list[str] = []
    found = read(calls, team="sales", name="carts", requester=SALES)["requests"][0]
    assert "automation" not in found and not any(c.endswith("/statuses") for c in calls)
