"""Locked output: the only write opens a draft PR, and only with valid input."""

import json

import httpx
import pytest
import yaml

from adap import authz, gitops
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
        ([{"choice": "TLS 1.2", "source": "platform policy"}], "names a policy"),
        ([{"choice": "TLS 1.2", "source": "platform policy", "policy": "adap-made-up"}], "names a policy"),
        ([{"choice": "name", "source": "platform ecosystem"}], "names a component"),
        ([{"choice": "name", "source": "platform ecosystem", "component": "made-up"}], "names a component"),
    ],
)
def test_refuses_choices_without_a_valid_source(choices, error):
    with pytest.raises(GuardError, match=error):
        gitops.propose(
            [RG], req("finance"), choices, ["check"], repo="my-org/gitops", token="t", client=github_fake([])
        )


def test_a_platform_policy_is_a_source_cited_by_name(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    choices = [{"choice": "TLS 1.2 minimum", "source": "platform policy", "policy": "adap-minimum-tls"}]
    result = gitops.propose([RG], req("finance"), choices, ["check"])
    assert "| TLS 1.2 minimum | platform policy | `adap-minimum-tls` |" in result["body"]


def test_the_platform_ecosystem_is_a_source_cited_by_component(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    choices = [{"choice": "name rg-data-brs-hml", "source": "platform ecosystem", "component": "resource-group"}]
    result = gitops.propose([RG], req("finance"), choices, ["check"])
    assert "| name rg-data-brs-hml | platform ecosystem | `resource-group` |" in result["body"]
    assert result["labels"] == [gitops.NO_STANDARD]  # knowing a component is not a reviewed standard for its type


def _git(*args: str, cwd=None) -> str:
    import subprocess

    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def bare_remote(tmp_path):
    """A local 'origin' with one commit on main, as the GitOps repository."""
    remote, seed = tmp_path / "gitops.git", tmp_path / "seed"
    _git("init", "-q", "--bare", "-b", "main", str(remote))
    _git("init", "-q", "-b", "main", str(seed))
    (seed / "README.md").write_text("gitops\n")
    _git("add", "-A", cwd=seed)
    _git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m", "seed", cwd=seed)
    _git("push", "-q", str(remote), "main", cwd=seed)
    return remote


def test_git_transport_pushes_a_branch_and_opens_the_draft_pr_over_the_api(tmp_path, monkeypatch):
    remote = bare_remote(tmp_path)
    monkeypatch.setenv("GITOPS_TRANSPORT", "git")
    monkeypatch.setenv("GITOPS_GIT_URL", str(remote))
    calls: list = []
    result = gitops.propose(aks(), req(), CHOICES, repo="my-org/gitops", token="t", client=github_fake(calls))
    branch = result["branch"]
    assert result["pr"] == "https://github.com/my-org/gitops/pull/1" and branch.startswith("adap/proposal-")
    assert [c[1] for c in calls] == ["/repos/my-org/gitops/pulls"]  # no git data API writes
    assert calls[0][2]["draft"] is True and calls[0][2]["head"] == branch
    files = _git("ls-tree", "-r", "--name-only", branch, cwd=remote).split()
    assert "instances/team-a/kro.run/akscluster-payments.yaml" in files and "README.md" in files
    assert _git("log", "--format=%s", "-1", branch, cwd=remote).startswith("[ADAP]")


def test_git_transport_refuses_a_proposal_that_is_already_open(tmp_path, monkeypatch):
    remote = bare_remote(tmp_path)
    monkeypatch.setenv("GITOPS_TRANSPORT", "git")
    monkeypatch.setenv("GITOPS_GIT_URL", str(remote))
    gitops.propose(aks(), req(), CHOICES, repo="my-org/gitops", token="t", client=github_fake([]))
    with pytest.raises(GuardError, match="already open"):
        gitops.propose(aks(), req(), CHOICES, repo="my-org/gitops", token="t", client=github_fake([]))


def test_unknown_transport_is_refused(monkeypatch):
    monkeypatch.setenv("GITOPS_TRANSPORT", "ftp")
    with pytest.raises(GuardError, match="GITOPS_TRANSPORT"):
        gitops.propose(aks(), req(), CHOICES, repo="my-org/gitops", token="t", client=github_fake([]))


def test_a_verified_requester_only_asks_for_their_own_teams():
    """ADR-0007: the request's team must be one of the requester's, before any HTTP call."""
    calls: list = []
    for teams, error in ((["team-b"], "may not ask for team 'team-a'"), ([], "no teams")):
        with pytest.raises(GuardError, match=error):
            gitops.propose(
                aks(),
                req(),
                CHOICES,
                requester={"sub": "u1", "teams": teams},
                repo="my-org/gitops",
                token="t",
                client=github_fake(calls),
            )
    assert calls == []


def test_a_shared_team_is_readable_by_others_but_never_written_for(monkeypatch):
    """ADR-0010 shares the reading of what a platform team marks, not the right to propose for that team."""
    monkeypatch.setenv("ADAP_SHARED_TEAMS", "team-a")
    calls: list = []
    with pytest.raises(GuardError, match="may not ask for team 'team-a'"):
        gitops.propose(
            aks(),
            req(),
            CHOICES,
            requester={"sub": "u1", "teams": ["team-b"]},
            repo="my-org/gitops",
            token="t",
            client=github_fake(calls),
        )
    assert calls == []


def test_the_proposal_records_who_asked():
    calls: list = []
    who: authz.Requester = {"sub": "u1", "teams": ["team-a"]}
    result = gitops.propose(
        aks(), req(), CHOICES, requester=who, repo="my-org/gitops", token="t", client=github_fake(calls)
    )
    assert result["requested_by"] == "u1"
    assert "Requested by `u1` (verified identity)" in next(b for _, path, b in calls if path.endswith("/pulls"))["body"]
    (content,) = result["files"].values()
    assert yaml.safe_load(content)["metadata"]["annotations"] == {"adap.io/requested-by": "u1"}
    # Who asks does not change the proposal's branch: the same manifests are still one proposal.
    anonymous = gitops.propose(aks(), req(), CHOICES, repo="my-org/gitops", token="t", client=github_fake([]))
    assert anonymous["branch"] == result["branch"]


def test_without_a_requester_the_proposal_says_authorization_is_off(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    result = gitops.propose(aks(), req(), CHOICES)
    assert result["requested_by"] is None and "authorization is off" in result["body"]
    assert "annotations" not in yaml.safe_load(next(iter(result["files"].values())))["metadata"]


REPO_REQUEST = {
    "apiVersion": "adap.io/v1alpha1",
    "kind": "RepositoryRequest",
    "metadata": {"name": "orders-api", "namespace": "sales"},
    "spec": {"template": "domain-api", "description": "Orders API"},
}
REPO_CHOICES = [{"choice": "domain-api template", "source": "platform ecosystem", "component": "source-repository"}]


def repo_request(**extra):
    request = {k: v for k, v in req(team="sales", **extra).items() if k != "environment"}
    request["summary"] = "Sales needs a repository for the orders API."
    return request


def test_a_repository_alone_needs_no_environment(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    result = gitops.propose([REPO_REQUEST], repo_request(), REPO_CHOICES)
    assert list(result["files"]) == ["requests/repositories/sales/orders-api.yaml"]


def test_a_cloud_resource_still_needs_an_environment():
    request = {k: v for k, v in req(team="finance").items() if k != "environment"}
    with pytest.raises(GuardError, match="environment"):
        gitops.propose([RG], request, CHOICES)
    with pytest.raises(GuardError, match="environment"):
        gitops.propose([{**REPO_REQUEST, "metadata": {"name": "x", "namespace": "finance"}}, RG], request, CHOICES)


def test_a_repository_request_has_the_organizations_standard(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    assert gitops.propose([REPO_REQUEST], repo_request(), REPO_CHOICES)["labels"] == []


def test_the_pr_says_who_applies(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    body = gitops.propose([REPO_REQUEST], repo_request(), REPO_CHOICES)["body"]
    assert "a repository request is carried out by the platform's automation" in body
    assert "environment `None`" not in body and "Team `sales`, via chat" in body


def test_an_instance_for_another_environment_is_refused():
    """The workload's path and cluster come from spec.environment: it must be the proposal's."""
    with pytest.raises(GuardError, match="environment"):
        gitops.propose(aks(environment="prd"), req(), CHOICES)
