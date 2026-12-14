"""The automation that carries out a merged repository request (ADR-0012), against a fake GitHub."""

import importlib.util
import json
import re
import subprocess
from pathlib import Path
from typing import Any

import httpx
import pytest
import yaml

from adap.schemas import ROOT

HERE = ROOT / "platform" / "repositories"
_spec = importlib.util.spec_from_file_location("create", HERE / "create.py")
assert _spec and _spec.loader
create = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(create)

REQUEST: dict[str, Any] = {
    "apiVersion": "adap.io/v1alpha1",
    "kind": "RepositoryRequest",
    "metadata": {"name": "orders-api", "namespace": "sales"},
    "spec": {"template": "domain-api", "description": "Orders API"},
}
PATH = Path("requests/repositories/sales/orders-api.yaml")


def write(root: Path, path: Path = PATH, request: dict | None = None) -> Path:
    (root / path).parent.mkdir(parents=True, exist_ok=True)
    (root / path).write_text(yaml.safe_dump(REQUEST if request is None else request))
    return path


def github(
    calls: list,
    *,
    template=True,
    team=True,
    existing: list[str] | None = None,
    source: str | None = "my-org/template-domain-api",
) -> httpx.Client:
    """existing: the topics of a repository that already has the requested name; None when it does not exist.
    source: the template that existing repository was generated from; None when it was not generated."""

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content) if request.content else None
        calls.append((request.method, request.url.path, body))
        path = request.url.path
        if request.method == "GET" and path == "/repos/my-org/template-domain-api":
            return httpx.Response(200, json={"is_template": True}) if template else httpx.Response(404)
        if request.method == "GET" and path == "/orgs/my-org/teams/sales":
            return httpx.Response(200, json={"slug": "sales"}) if team else httpx.Response(404)
        if request.method == "GET" and path == "/repos/my-org/orders-api":
            if existing is None:
                return httpx.Response(404)
            origin = {"template_repository": {"full_name": source}} if source else {}
            return httpx.Response(200, json={"topics": existing, **origin})
        if request.method == "POST" and path == "/repos/my-org/template-domain-api/generate":
            return httpx.Response(201, json={"full_name": "my-org/orders-api"})
        if request.method == "PUT" and path == "/repos/my-org/orders-api/topics":
            return httpx.Response(200, json=body)
        if request.method == "PUT" and path == "/orgs/my-org/teams/sales/repos/my-org/orders-api":
            return httpx.Response(204)
        return httpx.Response(500)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


def writes(calls: list) -> list:
    return [(m, p, b) for m, p, b in calls if m != "GET"]


def test_a_new_request_creates_a_private_repository_from_the_template(tmp_path):
    calls: list = []
    result = create.apply(write(tmp_path), tmp_path, "my-org", github(calls))
    assert result["outcome"] == "created" and result["repository"] == "my-org/orders-api"
    assert writes(calls) == [
        (
            "POST",
            "/repos/my-org/template-domain-api/generate",
            {"owner": "my-org", "name": "orders-api", "description": "Orders API", "private": True},
        ),
        ("PUT", "/repos/my-org/orders-api/topics", {"names": ["adap", "team-sales"]}),
        ("PUT", "/orgs/my-org/teams/sales/repos/my-org/orders-api", {"permission": "push"}),
    ]


def test_a_repository_adap_created_only_gets_its_team_access_completed(tmp_path):
    calls: list = []
    result = create.apply(write(tmp_path), tmp_path, "my-org", github(calls, existing=["adap", "team-sales"]))
    assert result["outcome"] == "completed"
    assert writes(calls) == [("PUT", "/orgs/my-org/teams/sales/repos/my-org/orders-api", {"permission": "push"})]


@pytest.mark.parametrize("topics", [[], ["adap", "team-checkout"], ["team-sales"]])
def test_a_name_another_team_owns_fails_and_writes_nothing(tmp_path, topics):
    calls: list = []
    result = create.apply(write(tmp_path), tmp_path, "my-org", github(calls, existing=topics))
    assert result["outcome"] == "failed" and "collision" in result["reason"]
    assert writes(calls) == []


@pytest.mark.parametrize("source", [None, "my-org/template-worker", "other-org/template-domain-api"])
def test_topics_alone_do_not_make_a_repository_adaps(tmp_path, source):
    """A repository admin can set topics, not the template a repository was generated from."""
    calls: list = []
    result = create.apply(
        write(tmp_path), tmp_path, "my-org", github(calls, existing=["adap", "team-sales"], source=source)
    )
    assert result["outcome"] == "failed" and "not my-org/template-domain-api" in result["reason"]
    assert writes(calls) == []


def test_a_request_whose_template_changed_says_so_instead_of_a_collision(tmp_path):
    """ADAP created it from another template and the request was edited later: say what differs."""
    calls: list = []
    client = github(calls, existing=["adap", "team-sales"], source="my-org/template-worker")
    result = create.apply(write(tmp_path), tmp_path, "my-org", client)
    assert result["outcome"] == "failed" and "collision" not in result["reason"]
    assert "my-org/template-worker" in result["reason"] and "my-org/template-domain-api" in result["reason"]
    assert writes(calls) == []


def test_a_missing_template_fails_before_anything_is_created(tmp_path):
    calls: list = []
    result = create.apply(write(tmp_path), tmp_path, "my-org", github(calls, template=False))
    assert result["outcome"] == "failed" and "template-domain-api" in result["reason"]
    assert writes(calls) == []


def test_a_missing_team_fails_before_anything_is_created(tmp_path):
    calls: list = []
    result = create.apply(write(tmp_path), tmp_path, "my-org", github(calls, team=False))
    assert result["outcome"] == "failed" and "team" in result["reason"]
    assert writes(calls) == []


def test_prefixes_shape_the_template_and_the_team(tmp_path):
    calls: list = []
    result = create.apply(
        write(tmp_path), tmp_path, "my-org", github(calls), template_prefix="tpl-", team_prefix="eng-"
    )
    assert result["outcome"] == "failed" and "tpl-domain-api" in result["reason"]
    assert ("GET", "/repos/my-org/tpl-domain-api", None) in calls


@pytest.mark.parametrize(
    "path",
    [
        Path("requests/repositories/checkout/orders-api.yaml"),
        Path("requests/repositories/sales/other-name.yaml"),
        Path("requests/repositories/sales/nested/orders-api.yaml"),
    ],
)
def test_a_file_whose_path_does_not_match_its_content_is_refused_without_calls(tmp_path, path):
    calls: list = []
    result = create.apply(write(tmp_path, path), tmp_path, "my-org", github(calls))
    assert result["outcome"] == "failed" and str(path) in result["reason"]
    assert calls == []


@pytest.mark.parametrize(
    "request_",
    [
        {**REQUEST, "spec": {"template": "domain-api"}},
        {**REQUEST, "spec": {**REQUEST["spec"], "visibility": "public"}},
        {**REQUEST, "metadata": {"name": "..", "namespace": "sales"}},
        {**REQUEST, "kind": "Anything"},
    ],
)
def test_an_invalid_file_fails_with_its_path(tmp_path, request_):
    calls: list = []
    result = create.apply(write(tmp_path, request=request_), tmp_path, "my-org", github(calls))
    assert result["outcome"] == "failed" and str(PATH) in result["reason"]
    assert calls == []


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, text=True).stdout.strip()


def test_deleted_files_are_not_selected_and_a_renamed_file_is_a_new_one(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "ci@example.com")
    git(tmp_path, "config", "user.name", "ci")
    for name in ("kept", "deleted", "renamed"):
        write(tmp_path, Path(f"requests/repositories/sales/{name}.yaml"))
    (tmp_path / "instances").mkdir()
    (tmp_path / "instances" / "x.yaml").write_text("a: 1\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "one")
    before = git(tmp_path, "rev-parse", "HEAD")
    write(tmp_path, Path("requests/repositories/sales/added.yaml"))
    (tmp_path / "requests/repositories/sales/deleted.yaml").unlink()
    git(tmp_path, "mv", "requests/repositories/sales/renamed.yaml", "requests/repositories/sales/moved.yaml")
    (tmp_path / "instances" / "x.yaml").write_text("a: 2\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "two")
    after = git(tmp_path, "rev-parse", "HEAD")
    # A rename is a new file at its new path: rename detection would pair deleted.yaml with added.yaml
    # (same content) and skip a real new request. A plain move then fails on its path, before any call.
    assert create.changed(before, after, tmp_path) == [
        Path("requests/repositories/sales/added.yaml"),
        Path("requests/repositories/sales/moved.yaml"),
    ]
    calls: list = []
    moved = create.apply(Path("requests/repositories/sales/moved.yaml"), tmp_path, "my-org", github(calls))
    assert moved["outcome"] == "failed" and calls == []
    every = create.changed("0" * 40, after, tmp_path)
    assert [p.name for p in every] == ["added.yaml", "kept.yaml", "moved.yaml"]
    assert create.changed("", after, tmp_path) == every


def test_main_fails_the_run_and_writes_a_summary_when_one_request_fails(tmp_path, monkeypatch):
    write(tmp_path)
    summary = tmp_path / "summary.md"
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITHUB_REPOSITORY_OWNER", "my-org")
    monkeypatch.setenv("GH_TOKEN", "t")
    monkeypatch.setenv("STATUS_TOKEN", "s")
    monkeypatch.setenv("GITHUB_REPOSITORY", "my-org/gitops")
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setattr(create, "changed", lambda before, after, root: [PATH])
    monkeypatch.setattr(create, "last_commit", lambda path, root: SHA)
    monkeypatch.setattr(create, "_client", lambda token: github([], team=False) if token == "t" else statuses_fake([]))
    assert create.main(["create.py", "", "HEAD"]) == 1
    assert "orders-api" in summary.read_text() and "failed" in summary.read_text()


def test_the_workflow_runs_only_after_a_merge_with_the_key_in_its_environment():
    workflow = yaml.safe_load((HERE / "workflow.yaml").read_text())
    on = workflow[True]  # PyYAML reads the key `on` as True
    assert on["push"]["paths"] == ["requests/repositories/**"] and "workflow_dispatch" in on
    assert workflow["permissions"] == {"contents": "read", "statuses": "write"}
    (job,) = workflow["jobs"].values()
    assert job["environment"] == "adap-repositories"
    text = (HERE / "workflow.yaml").read_text()
    assert re.findall(r"secrets\.[A-Z_]+", text) == ["secrets.ADAP_APP_PRIVATE_KEY"]
    (carry,) = [s for s in job["steps"] if "create.py" in str(s.get("run", ""))]
    assert carry["env"]["STATUS_TOKEN"] == "${{ github.token }}"  # the workflow's own token, not the App's
    assert "ref: ${{ vars.ADAP_REF }}" in text
    assert any("ADAP_REF" in str(s.get("run", "")) and "[0-9a-f]{40}" in str(s.get("run", "")) for s in job["steps"])
    uses = [s["uses"] for s in job["steps"] if "uses" in s]
    assert uses and all(re.match(r"^[\w.-]+/[\w.-]+@[0-9a-f]{40}$", u) for u in uses)


def test_the_automation_installs_only_pinned_packages_the_platform_also_pins():
    lines = (ROOT / "requirements.txt").read_text().splitlines()
    pinned = {line.split("==", 1)[0]: line.split("==", 1)[1] for line in lines if "==" in line}
    # One requirement per entry: "name==version" followed by its "--hash=sha256:" continuation lines.
    text = (HERE / "requirements.txt").read_text().replace("\\\n", " ")
    own = [line.split() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    assert own and all("==" in entry[0] for entry in own)
    assert all(pinned.get(entry[0].split("==", 1)[0]) == entry[0].split("==", 1)[1] for entry in own)
    assert all(any(h.startswith("--hash=sha256:") for h in entry[1:]) for entry in own)
    assert "--require-hashes" in (HERE / "workflow.yaml").read_text()


def test_a_team_too_long_for_a_github_topic_fails_before_anything_is_created(tmp_path):
    """GitHub topics have at most 50 characters: team-<namespace> must fit, or the repository is left stuck."""
    team = "a" * 46
    request = {**REQUEST, "metadata": {"name": "orders-api", "namespace": team}}
    calls: list = []
    path = write(tmp_path, Path(f"requests/repositories/{team}/orders-api.yaml"), request)
    result = create.apply(path, tmp_path, "my-org", github(calls))
    assert result["outcome"] == "failed" and calls == []


@pytest.mark.parametrize(
    "request_",
    [
        {**REQUEST, "spec": {"template": "domain-api\n", "description": "x"}},
        {**REQUEST, "metadata": {"name": "orders-api\n", "namespace": "sales"}},
    ],
)
def test_a_trailing_newline_is_not_a_valid_name(tmp_path, request_):
    calls: list = []
    result = create.apply(write(tmp_path, request=request_), tmp_path, "my-org", github(calls))
    assert result["outcome"] == "failed" and calls == []


def test_an_unknown_before_commit_reads_every_request_file(tmp_path):
    """After a force-push GitHub's `before` names a commit the clone does not have: read them all."""
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "ci@example.com")
    git(tmp_path, "config", "user.name", "ci")
    for name in ("one", "two"):
        write(tmp_path, Path(f"requests/repositories/sales/{name}.yaml"))
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "one")
    after = git(tmp_path, "rev-parse", "HEAD")
    assert create.changed("1" * 40, after, tmp_path) == [
        Path("requests/repositories/sales/one.yaml"),
        Path("requests/repositories/sales/two.yaml"),
    ]


SHA = "a" * 40


def statuses_fake(posted: list, *, refuse: bool = False) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        posted.append((request.url.path, json.loads(request.content)))
        return httpx.Response(403) if refuse else httpx.Response(201, json={})

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


def result(outcome: str, reason: str = "") -> dict[str, Any]:
    return {"path": str(PATH), "repository": "my-org/orders-api", "outcome": outcome, "reason": reason}


@pytest.mark.parametrize("outcome", ["created", "completed"])
def test_each_outcome_is_recorded_on_the_commit_that_last_changed_the_request(outcome):
    posted: list = []
    create.record(statuses_fake(posted), "my-org/gitops", SHA, result(outcome))
    assert posted == [
        (
            f"/repos/my-org/gitops/statuses/{SHA}",
            {
                "context": "adap/repository/orders-api",
                "state": "success",
                "description": outcome,
                "target_url": "https://github.com/my-org/orders-api",
            },
        )
    ]


def test_a_failure_is_recorded_with_its_reason_cut_and_no_target_url():
    posted: list = []
    reason = "collision: " + "x" * 300
    create.record(statuses_fake(posted), "my-org/gitops", SHA, result("failed", reason))
    ((_, body),) = posted
    assert body == {"context": "adap/repository/orders-api", "state": "failure", "description": reason[:140]}


def test_a_status_that_cannot_be_written_fails_the_run():
    with pytest.raises(httpx.HTTPStatusError):
        create.record(statuses_fake([], refuse=True), "my-org/gitops", SHA, result("created"))


def test_last_commit_is_the_commit_that_last_changed_the_file(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "ci@example.com")
    git(tmp_path, "config", "user.name", "ci")
    write(tmp_path)
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "one")
    first = git(tmp_path, "rev-parse", "HEAD")
    (tmp_path / "other.txt").write_text("x")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "two")
    assert create.last_commit(PATH, tmp_path) == first


def test_main_writes_the_status_with_the_workflows_token_and_not_the_apps(tmp_path, monkeypatch):
    write(tmp_path)
    app_calls: list = []
    status_calls: list = []
    clients = {"app-token": github(app_calls), "status-token": statuses_fake(status_calls)}
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("GITHUB_REPOSITORY_OWNER", "my-org")
    monkeypatch.setenv("GITHUB_REPOSITORY", "my-org/gitops")
    monkeypatch.setenv("GH_TOKEN", "app-token")
    monkeypatch.setenv("STATUS_TOKEN", "status-token")
    monkeypatch.delenv("GITHUB_STEP_SUMMARY", raising=False)
    monkeypatch.setattr(create, "changed", lambda before, after, root: [PATH])
    monkeypatch.setattr(create, "last_commit", lambda path, root: SHA)
    monkeypatch.setattr(create, "_client", lambda token: clients[token])
    assert create.main(["create.py", "", "HEAD"]) == 0
    assert [p for _, p, _ in app_calls if "/statuses/" in p] == []
    ((path, body),) = status_calls
    assert path == f"/repos/my-org/gitops/statuses/{SHA}" and body["state"] == "success"
