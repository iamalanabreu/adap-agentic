"""Where a request is: the proposal layer (GitHub pull request), the delivery layer (Argo CD) and the stage."""

import base64
import copy
import json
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
        {"path": BILLING, "type": "blob", "sha": "blob-billing"},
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
    "blobs": {
        "blob-billing": "apiVersion: kro.run/v1alpha1\nkind: Workload\nmetadata:\n  name: billing\n  namespace: sales\n"
        "spec:\n  image: example.com/billing:1.0.0\n"
    },
    "compare": {},
    "live": None,  # the live object Argo CD holds for the merged file: None answers 404
    "live_query": {
        "namespace": "sales",
        "resourceName": "billing",
        "group": "kro.run",
        "version": "v1alpha1",
        "kind": "Workload",
        "project": "sales",
    },
}
STATE: dict[str, Any] = {}
APPLICATION: dict[str, Any] = {
    "metadata": {"name": "sales-dev", "namespace": "argocd"},
    "spec": {
        "project": "sales",
        "source": {"repoURL": "https://github.com/my-org/gitops.git", "path": "workloads/dev/sales"},
        "destination": {"server": "https://kubernetes.default.svc", "namespace": "sales"},
    },
    "status": {
        "sync": {"status": "Synced", "revision": "abc123"},
        "operationState": {"phase": "Succeeded", "message": "successfully synced (all tasks run)"},
        "resources": [
            {
                "group": "kro.run",
                "version": "v1alpha1",
                "kind": "Workload",
                "namespace": "sales",
                "name": "billing",
                "status": "Synced",
            }
        ],
        "conditions": [],
    },
}
APPLICATIONS: list[dict[str, Any]] = []
NOT_REACHED = {"applies": False, "reason": "not applied yet"}  # Argo CD configured, readiness not reached


@pytest.fixture(autouse=True)
def repository(monkeypatch) -> None:
    STATE.clear()
    STATE.update(copy.deepcopy(BASE))
    APPLICATIONS[:] = [copy.deepcopy(APPLICATION)]
    monkeypatch.delenv("ARGOCD_URL", raising=False)
    monkeypatch.delenv("ARGOCD_TOKEN", raising=False)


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
            found = STATE["statuses"].get(parts[1], [])
            if isinstance(found, int):
                return httpx.Response(found, json={"message": "Resource not accessible by integration"})
            return httpx.Response(200, json=found)
        if parts[:2] == ["git", "blobs"] and parts[2] in STATE["blobs"]:
            content = base64.b64encode(STATE["blobs"][parts[2]].encode()).decode()
            return httpx.Response(200, json={"content": content, "encoding": "base64"})
        if parts[0] == "compare" and len(parts) == 2:
            commit, revision = parts[1].split("...")
            found = "identical" if commit == revision else STATE["compare"].get(parts[1], "ahead")
            return httpx.Response(200, json=found if isinstance(found, dict) else {"status": found})
        return httpx.Response(404)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


SALES: authz.Requester = {"sub": "u1", "teams": ["sales"]}


def argocd_fake(calls: list[str], answer: Any = None) -> httpx.Client:
    """The hub's Argo CD: the Applications in APPLICATIONS, or `answer` (a response or an error) for every call."""

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(f"{request.method} {request.url.path}")
        assert request.headers["Authorization"] == "Bearer argo-token"
        if isinstance(answer, Exception):
            raise answer
        if answer is not None:
            return answer
        if request.url.path == "/api/v1/applications":
            return httpx.Response(200, json={"items": APPLICATIONS})
        if request.url.path.startswith("/api/v1/applications/") and request.url.path.endswith("/resource"):
            assert dict(request.url.params) == STATE["live_query"]
            found = STATE["live"]
            if isinstance(found, httpx.Response):
                return found
            if found is None:
                return httpx.Response(404, json={"error": "not found", "code": 5})
            return httpx.Response(200, json={"manifest": found if isinstance(found, str) else json.dumps(found)})
        return httpx.Response(404)

    return httpx.Client(
        base_url="https://argocd.example.com",
        transport=httpx.MockTransport(handler),
        headers={"Authorization": "Bearer argo-token"},
    )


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


def delivered(argo: list[str] | None = None, answer: Any = None, name: str = "billing") -> dict[str, Any]:
    """The merged request of this name, read with the fake Argo CD."""
    found = read([], team="sales", name=name, argocd=argocd_fake([] if argo is None else argo, answer), requester=SALES)
    return next(r for r in found["requests"] if r["proposal"]["state"] == "merged")


def test_without_argocd_the_stage_stops_at_merged(monkeypatch):
    found = read([], team="sales", name="billing", requester=SALES)["requests"]
    assert found[0]["stage"] == "merged" and found[0]["delivery"] == {"configured": False}
    assert found[0]["readiness"] == {"configured": False}
    monkeypatch.setenv("ARGOCD_URL", "https://argocd.example.com")  # a URL without a token is not configured
    found = read([], team="sales", name="billing", requester=SALES)["requests"]
    assert found[0]["stage"] == "merged" and found[0]["delivery"] == {"configured": False}


def test_the_application_with_the_longest_path_covers_the_file():
    wide = copy.deepcopy(APPLICATION)
    wide["metadata"]["name"] = "everything"
    wide["spec"]["source"]["path"] = "workloads"
    near = copy.deepcopy(APPLICATION)
    near["metadata"]["name"] = "not-a-parent"
    near["spec"]["source"]["path"] = "workloads/dev/sal"
    APPLICATIONS[:] = [wide, near, copy.deepcopy(APPLICATION)]
    found = delivered()
    assert found["stage"] == "not-ready"
    assert found["delivery"] == {
        "application": "sales-dev",
        "project": "sales",
        "sync": "Synced",
        "revision": "abc123",
        "applied_merge": True,
        "resource_sync": "Synced",
        "operation": "Succeeded",
        "error_conditions": [],
        "retries": 0,
    }


@pytest.mark.parametrize(
    "url",
    ["https://github.com/my-org/gitops.git", "git@github.com:My-Org/gitops.git", "https://github.com/my-org/gitops"],
)
def test_the_repository_url_matches_in_any_form(url):
    APPLICATIONS[0]["spec"]["source"]["repoURL"] = url
    assert delivered()["delivery"]["application"] == "sales-dev"
    assert status._repo_key(url) == "my-org/gitops"


def test_an_application_with_several_sources_is_matched_by_any():
    source = APPLICATIONS[0]["spec"].pop("source")
    APPLICATIONS[0]["spec"]["sources"] = [{"repoURL": "https://github.com/my-org/charts.git", "path": "."}, source]
    found = delivered()
    assert found["delivery"]["application"] == "sales-dev" and found["stage"] == "not-ready"


def test_no_application_covers_the_path():
    APPLICATIONS[0]["spec"]["source"]["repoURL"] = "https://github.com/my-org/other.git"
    found = delivered()
    assert found["stage"] == "merged" and found["delivery"]["application"] is None
    assert found["delivery"]["reason"] == "no Argo CD Application covers this path"
    assert found["readiness"] == {"applies": False, "reason": "no Argo CD Application covers this path"}


def test_a_merge_argocd_has_not_applied_is_not_synced(monkeypatch):
    APPLICATIONS[0]["status"]["sync"]["revision"] = "old999"
    monkeypatch.setitem(STATE["compare"], "abc123...old999", "behind")
    found = delivered()
    assert found["stage"] == "not-synced" and found["delivery"]["applied_merge"] is False


def test_a_resource_argocd_does_not_hold_is_not_synced():
    APPLICATIONS[0]["status"]["resources"] = []
    found = delivered()
    assert found["stage"] == "not-synced" and found["delivery"]["resource_sync"] is None


def out_of_sync() -> None:
    """A change caught in a refused sync: Argo CD did not apply this request's resource (facts item 9)."""
    APPLICATIONS[0]["status"]["resources"][0]["status"] = "OutOfSync"


def test_a_failed_sync_carries_its_message_cut():
    out_of_sync()
    APPLICATIONS[0]["status"]["operationState"] = {"phase": "Failed", "message": "x" * 2000}
    found = delivered()
    assert found["stage"] == "sync-failed" and found["delivery"]["operation"] == "Failed"
    assert found["delivery"]["message"] == "x" * status.MAX_TEXT
    assert found["readiness"] == NOT_REACHED


def test_a_sync_argo_cd_keeps_retrying_is_failed_with_its_message():
    refused = (
        "one or more synchronization tasks are not valid: resource :ConfigMap is not permitted in project workloads"
    )
    out_of_sync()
    APPLICATIONS[0]["status"]["operationState"] = {
        "phase": "Running",
        "retryCount": 3,
        "message": f"{refused}. Retrying attempt #3 at 2026-12-14T10:00:00Z.",
    }
    found = delivered()
    assert found["stage"] == "sync-failed" and found["delivery"]["operation"] == "Running"
    assert found["delivery"]["retries"] == 3
    assert found["delivery"]["message"] == f"{refused}. Retrying attempt #3 at 2026-12-14T10:00:00Z."
    assert found["readiness"] == NOT_REACHED


def test_a_running_sync_with_no_retry_is_not_failed():
    APPLICATIONS[0]["status"]["operationState"] = {"phase": "Running"}
    APPLICATIONS[0]["status"]["resources"] = []
    found = delivered()
    assert found["stage"] == "not-synced" and found["delivery"]["retries"] == 0


@pytest.mark.parametrize("count", ["3", True, 1.5])
def test_a_retry_count_of_another_type_is_a_delivery_error(count):
    APPLICATIONS[0]["status"]["operationState"] = {"phase": "Running", "retryCount": count}
    found = delivered()
    assert found["stage"] == "merged" and set(found["delivery"]) == {"error"}
    assert found["proposal"]["commit"] == "abc123" and found["proposal"]["pr"] == 31


def test_an_error_condition_is_a_failed_sync():
    out_of_sync()
    del APPLICATIONS[0]["status"]["operationState"]
    APPLICATIONS[0]["status"]["conditions"] = [
        {"type": "SyncWarning", "message": "not this one"},
        {"type": "ComparisonError", "message": "rpc error: path does not exist"},
    ]
    found = delivered()
    assert found["stage"] == "sync-failed" and found["delivery"]["message"] == "rpc error: path does not exist"


def test_a_past_successful_sync_does_not_hide_a_current_error():
    out_of_sync()
    APPLICATIONS[0]["status"]["conditions"] = [{"type": "ComparisonError", "message": "rpc error: path does not exist"}]
    found = delivered()
    assert found["stage"] == "sync-failed" and found["delivery"]["operation"] == "Succeeded"
    assert found["delivery"]["message"] == "rpc error: path does not exist"


@pytest.mark.parametrize("answer", [httpx.Response(401), httpx.Response(503), httpx.ConnectTimeout("t")])
def test_argocd_down_still_answers_the_proposal(answer):
    found = delivered(answer=answer)
    assert found["stage"] == "merged" and "error" in found["delivery"]
    assert len(found["delivery"]["error"]) <= status.MAX_TEXT
    assert found["proposal"]["commit"] == "abc123" and found["proposal"]["pr"] == 31


def test_an_argocd_answer_that_is_not_json_is_an_error():
    found = delivered(answer=httpx.Response(200, text="<html>sign in</html>"))
    assert found["stage"] == "merged" and "error" in found["delivery"]


def test_only_a_merged_request_other_than_a_repository_request_calls_argocd():
    argo: list[str] = []
    (opened,) = read([], team="sales", name="orders-api", argocd=argocd_fake(argo), requester=SALES)["requests"]
    assert opened["stage"] == "waiting-review" and opened["readiness"] == NOT_REACHED
    read([], team="sales", name="orders-web", argocd=argocd_fake(argo), requester=SALES)
    assert argo == []
    delivered(argo)
    assert argo == ["GET /api/v1/applications", "GET /api/v1/applications/sales-dev/resource"]


@pytest.mark.parametrize(
    "broken",
    ["applications are a list", "a condition is text", "a resource is text", "a message is a mapping", "no compare"],
)
def test_an_argocd_or_github_answer_of_another_shape_is_an_error(monkeypatch, broken):
    app = APPLICATIONS[0]
    answer = None
    if broken == "applications are a list":
        answer = httpx.Response(200, json=[app])
    elif broken == "a condition is text":
        app["status"]["conditions"] = ["ComparisonError"]
    elif broken == "a resource is text":
        app["status"]["resources"] = ["billing"]
    elif broken == "a message is a mapping":
        app["status"]["operationState"]["message"] = {"text": "synced"}
    else:
        app["status"]["sync"]["revision"] = "old999"
        monkeypatch.setitem(STATE["compare"], "abc123...old999", {"message": "Not Found"})
    found = delivered(answer=answer)
    assert found["stage"] == "merged" and set(found["delivery"]) == {"error"}
    assert found["readiness"] == {"applies": False, "reason": "the delivery layer could not be read"}


READY = {
    "type": "Ready",
    "status": "True",
    "reason": "Succeeded",
    "lastTransitionTime": "2026-12-14T12:00:00Z",
    "observedGeneration": 2,  # not one of the fields that leave the manifest
}


def live(state: str | None = "ACTIVE", conditions: list[Any] | None = None, **projected: Any) -> dict[str, Any]:
    """The billing Workload as the cluster holds it, with a spec and metadata that must never leave."""
    found: dict[str, Any] = {
        "apiVersion": "kro.run/v1alpha1",
        "kind": "Workload",
        "metadata": {
            "name": "billing",
            "namespace": "sales",
            "annotations": {"kubectl.kubernetes.io/last-applied-configuration": "registry.example.com"},
        },
        "spec": {"image": "registry.example.com/billing:1.0.0"},
        "status": {"conditions": [READY] if conditions is None else conditions, **projected},
    }
    if state is not None:
        found["status"]["state"] = state
    return found


def not_ready(message: str = "...", severity: str = "Error", reason: str = "SkuNotAvailable") -> dict[str, Any]:
    return {"type": "Ready", "status": "False", "severity": severity, "reason": reason, "message": message}


def test_only_conditions_and_state_leave_the_manifest(monkeypatch):
    # the live manifest also holds spec.image and metadata.annotations
    monkeypatch.setitem(STATE, "live", live(storage=[READY], replicas=2, images=["registry.example.com/x"]))
    found = delivered()
    assert set(found["readiness"]) == {"found", "ready", "failed", "state", "conditions", "resources"}
    assert "registry.example.com" not in json.dumps(found)
    assert found["readiness"]["conditions"] == [
        {"type": "Ready", "status": "True", "reason": "Succeeded", "lastTransitionTime": "2026-12-14T12:00:00Z"}
    ]
    assert list(found["readiness"]["resources"]) == ["storage"]


def test_an_active_instance_is_ready(monkeypatch):
    monkeypatch.setitem(STATE, "live", live())
    found = delivered()
    assert found["stage"] == "ready"
    assert found["readiness"] == {
        "found": True,
        "ready": True,
        "failed": False,
        "state": "ACTIVE",
        "conditions": [
            {"type": "Ready", "status": "True", "reason": "Succeeded", "lastTransitionTime": "2026-12-14T12:00:00Z"}
        ],
        "resources": {},
    }


def test_an_instance_still_in_progress_is_not_ready(monkeypatch):
    monkeypatch.setitem(STATE, "live", live("IN_PROGRESS", [not_ready("waiting", "Info", "NotReady")]))
    found = delivered()
    assert found["stage"] == "not-ready" and found["readiness"]["state"] == "IN_PROGRESS"
    assert found["readiness"]["ready"] is False and found["readiness"]["failed"] is False
    # an ACTIVE state with a Ready condition that is false is not ready either
    monkeypatch.setitem(STATE, "live", live("ACTIVE", [READY], storage=[not_ready(severity="Warning")]))
    assert delivered()["stage"] == "not-ready"


def test_a_projected_error_makes_the_instance_failed(monkeypatch):
    # status.storage = [{"type": "Ready", "status": "False", "severity": "Error", "reason": "SkuNotAvailable", ...}]
    projected = {"resourceGroup": [READY], "storage": [not_ready("the SKU is not available in this region")]}
    monkeypatch.setitem(STATE, "live", live("IN_PROGRESS", [], **projected))  # kro keeps IN_PROGRESS
    found = delivered()
    assert found["stage"] == "failed" and found["readiness"]["resources"]["storage"][0]["reason"] == "SkuNotAvailable"
    assert found["readiness"]["failed"] is True and found["readiness"]["ready"] is False
    monkeypatch.setitem(STATE, "live", live("FAILED", []))
    assert delivered()["stage"] == "failed"


def test_an_aso_resource_without_a_golden_path_reads_its_own_ready_condition(monkeypatch):
    carts = "apiVersion: storage.azure.com/v1api20230101\nkind: StorageAccount\nmetadata:\n  name: carts\n"
    monkeypatch.setitem(STATE["blobs"], "blob-carts", carts + "  namespace: sales\n")
    STATE["tree"][1]["sha"] = "blob-carts"
    APPLICATIONS[0]["spec"]["source"]["path"] = "instances/sales"
    APPLICATIONS[0]["status"]["resources"] = [
        {"group": "storage.azure.com", "kind": "StorageAccount", "namespace": "sales", "name": "carts"}
    ]
    APPLICATIONS[0]["status"]["resources"][0]["status"] = "Synced"
    query = {"resourceName": "carts", "group": "storage.azure.com", "version": "v1api20230101"}
    query["kind"] = "StorageAccount"
    monkeypatch.setitem(STATE, "live_query", {**STATE["live_query"], **query})
    aso: dict[str, Any] = {"apiVersion": "storage.azure.com/v1api20230101", "kind": "StorageAccount"}
    aso["status"] = {"conditions": [READY]}
    monkeypatch.setitem(STATE, "live", aso)
    found = delivered(name="carts")
    assert found["stage"] == "ready" and found["readiness"]["state"] is None
    aso["status"]["conditions"] = [not_ready("the SKU is not available")]
    found = delivered(name="carts")
    assert found["stage"] == "failed" and found["readiness"]["conditions"][0]["severity"] == "Error"
    aso["status"]["conditions"] = [not_ready("retrying", "Warning", "Reconciling")]
    assert delivered(name="carts")["stage"] == "not-ready"


@pytest.mark.parametrize("manifest", ['{"apiVersion": "kro.run/v1alpha1", "kind": "Workload"}', "not json"])
def test_no_status_yet_is_not_ready_and_never_raises(monkeypatch, manifest):
    monkeypatch.setitem(STATE, "live", manifest)
    found = delivered()
    assert found["stage"] == "not-ready"
    assert found["readiness"] == {
        "found": True,
        "ready": False,
        "failed": False,
        "state": None,
        "conditions": [],
        "resources": {},
    }


def test_an_object_argocd_does_not_have_is_not_ready():
    found = delivered()
    assert found["stage"] == "not-ready" and found["readiness"] == {"found": False}


def test_a_long_message_is_cut(monkeypatch):
    monkeypatch.setitem(STATE, "live", live("IN_PROGRESS", [not_ready("x" * 2000)], storage=[not_ready("y" * 2000)]))
    readiness = delivered()["readiness"]
    assert readiness["conditions"][0]["message"] == "x" * status.MAX_TEXT
    assert readiness["resources"]["storage"][0]["message"] == "y" * status.MAX_TEXT


@pytest.mark.parametrize(
    "answer",
    [
        httpx.Response(403, json={"error": "permission denied"}),
        httpx.Response(200, text="<html>sign in</html>"),
        httpx.Response(200, json=[]),
        httpx.Response(200, json={}),
        httpx.Response(200, json={"manifest": {"status": {}}}),
    ],
)
def test_a_readiness_answer_that_fails_or_has_another_shape_is_an_error(monkeypatch, answer):
    monkeypatch.setitem(STATE, "live", answer)
    found = delivered()
    assert found["stage"] == "not-ready" and set(found["readiness"]) == {"error"}
    assert found["delivery"]["application"] == "sales-dev"


def test_readiness_is_read_only_once_the_resource_is_synced():
    APPLICATIONS[0]["status"]["resources"] = []
    argo: list[str] = []
    found = delivered(argo)
    assert found["stage"] == "not-synced" and found["readiness"] == NOT_REACHED
    assert argo == ["GET /api/v1/applications"]


# --- a delivered request goes on to readiness, whatever the rest of its Application does (ruling R9)

FAILED_OTHER_FILE = "one or more synchronization tasks are not valid: resource :ConfigMap is not permitted"


@pytest.mark.parametrize(
    "operation",
    [
        {"phase": "Failed", "message": f"{FAILED_OTHER_FILE} (retried 5 times)."},
        {"phase": "Running", "retryCount": 2, "message": f"{FAILED_OTHER_FILE}. Retrying attempt #2."},
    ],
)
def test_a_delivered_request_is_ready_while_its_application_fails_on_another_file(monkeypatch, operation):
    APPLICATIONS[0]["status"]["operationState"] = operation
    APPLICATIONS[0]["status"]["conditions"] = [{"type": "SyncError", "message": FAILED_OTHER_FILE}]
    monkeypatch.setitem(STATE, "live", live())
    found = delivered()
    assert found["stage"] == "ready" and found["readiness"]["state"] == "ACTIVE"
    assert found["delivery"]["operation"] == operation["phase"] and found["delivery"]["error_conditions"] == [
        "SyncError"
    ]
    assert "message" not in found["delivery"] and FAILED_OTHER_FILE not in json.dumps(found)


def test_a_request_not_applied_while_its_application_fails_is_sync_failed():
    APPLICATIONS[0]["status"]["operationState"] = {"phase": "Failed", "message": FAILED_OTHER_FILE}
    APPLICATIONS[0]["status"]["sync"]["revision"] = "old999"
    STATE["compare"]["abc123...old999"] = "behind"
    found = delivered()
    assert found["stage"] == "sync-failed" and found["delivery"]["message"] == FAILED_OTHER_FILE


# --- everything the cluster writes is bounded


def test_conditions_and_projected_keys_are_capped_and_cut(monkeypatch):
    many = [not_ready(f"m{i}", "Info", "NotReady") for i in range(2000)]
    projected = {f"{'k' * 5000}{i}": [READY] for i in range(300)}
    monkeypatch.setitem(STATE, "live", live("IN_PROGRESS", many, **projected))
    readiness = delivered()["readiness"]
    assert len(readiness["conditions"]) == status.MAX_CONDITIONS
    assert len(readiness["resources"]) <= status.MAX_KEYS
    assert all(len(k) <= status.MAX_KEY for k in readiness["resources"])
    assert "cut" in readiness["warning"]
    assert len(json.dumps(readiness)) < 100_000


def test_the_worst_live_object_still_gives_a_small_answer(monkeypatch):
    long = {k: "x" * 5000 for k in status.CONDITION_FIELDS} | {"type": "Ready" + "x" * 5000, "status": "False"}
    projected = {f"k{i}": [long] * 50 for i in range(50)}
    monkeypatch.setitem(STATE, "live", live("IN_PROGRESS", [long] * 50, **projected))
    readiness = delivered()["readiness"]
    shown = readiness["conditions"][0]
    assert len(shown["message"]) == status.MAX_TEXT
    assert all(len(shown[k]) <= status.MAX_KEY for k in status.CONDITION_FIELDS if k != "message")
    assert len(json.dumps(readiness)) < 100_000


def test_a_long_projected_list_is_capped(monkeypatch):
    monkeypatch.setitem(STATE, "live", live("ACTIVE", [READY], storage=[READY] * 50))
    readiness = delivered()["readiness"]
    assert len(readiness["resources"]["storage"]) == status.MAX_CONDITIONS and "warning" in readiness


def test_nothing_cut_means_no_warning(monkeypatch):
    monkeypatch.setitem(STATE, "live", live(storage=[READY]))
    assert "warning" not in delivered()["readiness"]


def test_a_malformed_condition_keeps_the_well_formed_ones(monkeypatch):
    monkeypatch.setitem(STATE, "live", live("ACTIVE", [READY, "broken"], storage=[{"type": 1}, not_ready()]))
    found = delivered()
    assert found["readiness"]["conditions"][0]["type"] == "Ready"
    assert found["readiness"]["resources"]["storage"] == [
        {"type": "Ready", "status": "False", "reason": "SkuNotAvailable", "severity": "Error", "message": "..."}
    ]
    assert found["stage"] == "failed"


# --- every text of the delivery and automation layers is checked and cut


def test_a_long_application_field_is_cut():
    APPLICATIONS[0]["metadata"]["name"] = "a" * 2000
    APPLICATIONS[0]["status"]["sync"]["status"] = "s" * 2000
    found = delivered()
    assert found["delivery"]["application"] == "a" * status.MAX_TEXT
    assert found["delivery"]["sync"] == "s" * status.MAX_TEXT


@pytest.mark.parametrize("field", ["project", "sync", "revision", "operation", "resource_sync"])
def test_a_delivery_field_that_is_not_text_is_an_error(field):
    app = APPLICATIONS[0]
    where = {
        "project": (app["spec"], "project"),
        "sync": (app["status"]["sync"], "status"),
        "revision": (app["status"]["sync"], "revision"),
        "operation": (app["status"]["operationState"], "phase"),
        "resource_sync": (app["status"]["resources"][0], "status"),
    }
    holder, key = where[field]
    holder[key] = {"not": "text"}
    found = delivered()
    assert found["stage"] == "merged" and set(found["delivery"]) == {"error"}


def test_automation_text_is_cut_and_checked(monkeypatch):
    long = outcome("failure", "d" * 2000)
    long["target_url"] = "https://github.com/my-org/" + "u" * 2000
    monkeypatch.setitem(STATE["statuses"], "def456", [long])
    found = repository_request()
    assert found["automation"]["description"] == "d" * status.MAX_TEXT
    assert len(found["automation"]["url"]) == status.MAX_TEXT
    broken = outcome("failure", "x")
    broken["description"] = ["not", "text"]
    monkeypatch.setitem(STATE["statuses"], "def456", [broken])
    found = repository_request()
    assert found["stage"] == "merged" and set(found["automation"]) == {"error"}


def test_a_refused_commit_status_read_is_an_automation_error(monkeypatch):
    monkeypatch.setitem(STATE["statuses"], "def456", 403)
    found = repository_request()
    assert found["stage"] == "merged" and found["automation"] == {"error": "the automation read failed: HTTP 403"}
    assert found["proposal"]["commit"] == "def456"


# --- error texts name the layer and the code, never the hub's address


@pytest.mark.parametrize(
    ("answer", "error"),
    [
        (httpx.Response(401), "the delivery read failed: HTTP 401"),
        (httpx.ConnectTimeout("connecting to https://argocd.example.com"), "the delivery read failed: ConnectTimeout"),
    ],
)
def test_a_delivery_error_says_the_layer_and_the_code(answer, error):
    found = delivered(answer=answer)
    assert found["delivery"] == {"error": error}
    assert "argocd.example.com" not in json.dumps(found) and "httpx" not in json.dumps(found)


def test_a_malformed_argocd_url_is_a_delivery_error(monkeypatch):
    monkeypatch.setenv("ARGOCD_URL", "http://[::1")  # never reaches a network: the client cannot be built
    monkeypatch.setenv("ARGOCD_TOKEN", "argo-token")
    found = read([], team="sales", name="billing", requester=SALES)["requests"]
    merged = next(r for r in found if r["proposal"]["state"] == "merged")
    assert merged["stage"] == "merged" and merged["delivery"] == {"error": "the delivery read failed: InvalidURL"}
    assert merged["proposal"]["pr"] == 31


# --- a file that is not one namespaced manifest, and the reason readiness was not read


@pytest.mark.parametrize(
    "blob",
    [
        "apiVersion: kro.run/v1alpha1\nkind: Workload\nmetadata:\n  name: billing\n---\nkind: Workload\n",
        "apiVersion: v1\nkind: Namespace\nmetadata:\n  name: billing\n",
    ],
)
def test_a_file_that_is_not_one_namespaced_manifest_is_not_identified(monkeypatch, blob):
    monkeypatch.setitem(STATE["blobs"], "blob-billing", blob)
    argo: list[str] = []
    found = delivered(argo)
    assert found["stage"] == "merged"
    assert found["delivery"] == {"application": None, "reason": status.UNIDENTIFIED}
    assert found["readiness"] == {"applies": False, "reason": status.UNIDENTIFIED}
    assert argo == []


def test_a_failed_application_list_is_read_once_per_answer(monkeypatch):
    STATE["tree"].append({"path": "workloads/prd/sales/billing.yaml", "type": "blob", "sha": "blob-billing"})
    monkeypatch.setitem(STATE["commits"], "workloads/prd/sales/billing.yaml", "abc123")
    argo: list[str] = []
    found = read([], team="sales", name="billing", argocd=argocd_fake(argo, httpx.Response(503)), requester=SALES)
    merged = [r for r in found["requests"] if r["proposal"]["state"] == "merged"]
    assert len(merged) == 2 and all(r["delivery"] == {"error": "the delivery read failed: HTTP 503"} for r in merged)
    assert argo == ["GET /api/v1/applications"]
