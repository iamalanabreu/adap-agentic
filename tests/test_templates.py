"""The organization's template repositories, read-only (ADR-0012): what a new repository starts from."""

import json

import httpx
import pytest

from adap import templates, tools
from adap.templates import TemplateError

REPOS = [
    {"name": "template-worker", "is_template": True, "description": "A queue worker", "default_branch": "main"},
    {"name": "template-old", "is_template": False, "description": "Not a template", "default_branch": "main"},
    {"name": "orders-api", "is_template": True, "description": "No prefix", "default_branch": "main"},
]
TREE = [
    {"path": "README.md", "type": "blob"},
    {"path": ".github", "type": "tree"},
    {"path": ".github/workflows/ci.yaml", "type": "blob"},
]


def github(calls: list[str], tree: list[dict] | None = None) -> httpx.Client:
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.path)
        assert request.headers["Authorization"] == "Bearer t"
        if request.url.path == "/orgs/my-org/repos":
            return httpx.Response(200, json=REPOS if request.url.params.get("page") == "1" else [])
        if request.url.path == "/repos/my-org/template-worker/readme":
            return httpx.Response(200, text="# Worker\n\nReads a queue.")
        if request.url.path == "/repos/my-org/template-worker/git/trees/main":
            return httpx.Response(200, json={"tree": TREE if tree is None else tree, "truncated": False})
        return httpx.Response(404)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


@pytest.fixture
def org(monkeypatch):
    monkeypatch.setenv("ADAP_TEMPLATE_ORG", "my-org")
    monkeypatch.setenv("ADAP_TEMPLATE_TOKEN", "t")
    monkeypatch.delenv("ADAP_TEMPLATE_PREFIX", raising=False)


def test_without_configuration_it_simulates_from_the_generic_templates(monkeypatch):
    monkeypatch.delenv("ADAP_TEMPLATE_ORG", raising=False)
    monkeypatch.delenv("ADAP_TEMPLATE_TOKEN", raising=False)
    found = templates.listing()
    assert found["simulated"] is True
    assert [t["name"] for t in found["templates"]] == ["domain-api", "worker"]
    assert all(t["description"] for t in found["templates"])
    worker = templates.read("worker")
    assert worker["simulated"] is True and ".github/workflows/ci.yaml" in worker["files"] and worker["readme"]


def test_it_lists_only_template_repositories_with_the_prefix(org):
    found = templates.listing(client=github([]))
    assert found == {"simulated": False, "templates": [{"name": "worker", "description": "A queue worker"}]}


def test_reading_a_template_gives_readme_and_paths(org):
    found = templates.read("worker", client=github([]))
    assert found["readme"] == "# Worker\n\nReads a queue."
    assert found["files"] == ["README.md", ".github/workflows/ci.yaml"]
    assert found["simulated"] is False and found["name"] == "worker"


@pytest.mark.parametrize("name", ["old", "template-old", "orders-api", "../worker"])
def test_a_name_that_is_not_a_template_is_refused_without_reading_it(org, name):
    calls: list[str] = []
    with pytest.raises(TemplateError, match="worker"):
        templates.read(name, client=github(calls))
    assert not [c for c in calls if c.startswith("/repos/")]


def test_more_than_300_files_are_cut_with_a_warning(org):
    many = [{"path": f"src/f{i}.py", "type": "blob"} for i in range(301)]
    found = templates.read("worker", client=github([], tree=many))
    assert len(found["files"]) == 300 and "300" in found["warning"]


def test_the_tool_lists_without_a_name_and_answers_errors_as_data(monkeypatch):
    monkeypatch.delenv("ADAP_TEMPLATE_ORG", raising=False)
    monkeypatch.delenv("ADAP_TEMPLATE_TOKEN", raising=False)
    assert [t["name"] for t in json.loads(tools.read_template())["templates"]] == ["domain-api", "worker"]
    assert "domain-api" in json.loads(tools.read_template("nope"))["error"]


def test_describe_kind_points_a_repository_request_at_the_templates():
    """A repository request's standard is the organization's template, not a missing house standard note."""
    found = json.loads(tools.describe_kind("adap.io/v1alpha1", "RepositoryRequest"))
    assert "read_template" in found["standard"] and "house_standard" not in found
    assert found["spec"]["required"] == ["template", "description"]


def test_an_empty_prefix_means_the_default(org, monkeypatch):
    """The automation reads an empty ADAP_TEMPLATE_PREFIX as the default; the agent must agree."""
    monkeypatch.setenv("ADAP_TEMPLATE_PREFIX", "")
    assert [t["name"] for t in templates.listing(client=github([]))["templates"]] == ["worker"]


def test_more_than_1000_repositories_warns(org):
    """After the last page it reads, a full page means templates may be missing from the list."""
    full = [{"name": f"repo-{i}", "is_template": False} for i in range(100)]
    pages: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        pages.append(request.url.params["page"])
        return httpx.Response(200, json=full)

    client = httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))
    found = templates.listing(client=client)
    assert len(pages) == templates.MAX_PAGES and "1000" in found["warning"]


def test_a_full_listing_without_more_pages_does_not_warn(org):
    assert "warning" not in templates.listing(client=github([]))


def test_a_template_without_readme_warns(org):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/orgs/my-org/repos":
            return httpx.Response(200, json=REPOS if request.url.params.get("page") == "1" else [])
        if request.url.path == "/repos/my-org/template-worker/git/trees/main":
            return httpx.Response(200, json={"tree": TREE, "truncated": True})
        return httpx.Response(404)

    client = httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))
    found = templates.read("worker", client=client)
    assert found["readme"] == "" and "README" in found["warning"] and "truncated" in found["warning"]


def test_a_name_missing_from_a_partial_listing_says_the_listing_was_partial(org):
    full = [{"name": f"repo-{i}", "is_template": False} for i in range(100)]
    client = httpx.Client(
        base_url="https://api.github.com", transport=httpx.MockTransport(lambda r: httpx.Response(200, json=full))
    )
    with pytest.raises(TemplateError, match="1000"):
        templates.read("worker", client=client)
