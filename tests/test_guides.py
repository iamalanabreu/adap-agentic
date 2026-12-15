"""Capability guides (ADR-0011): the platform's own text for one kind of request, read on demand."""

import json
from pathlib import Path

import pytest

from adap import guides, schemas, tools

GUIDE = '---\nname: {name}\ndescription: "{description}"\n---\n\n# {name}\n'


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """One capability guide, one golden path (it has an RGD) and the folder that holds the blueprints."""
    (tmp_path / "web-thing").mkdir()
    (tmp_path / "web-thing" / "SKILL.md").write_text(GUIDE.format(name="web-thing", description="Use when A."))
    (tmp_path / "kro-thing" / "assets" / "platform").mkdir(parents=True)
    (tmp_path / "kro-thing" / "SKILL.md").write_text(GUIDE.format(name="kro-thing", description="Use when K."))
    (tmp_path / "kro-thing" / "assets" / "platform" / "rgd.yaml").write_text("kind: ResourceGraphDefinition\n")
    (tmp_path / ".blueprints").mkdir()
    (tmp_path / ".blueprints" / "x.json").write_text("{}")
    return tmp_path


def test_the_index_lists_only_capability_guides(root):
    assert guides.index(root) == [{"name": "web-thing", "description": "Use when A."}]


@pytest.mark.parametrize(
    "text",
    [
        "# no front matter\n",
        "---\nname: web-thing\n---\n\n# front matter, no description\n",
        "---\ndescription: Use when: the YAML is not valid\n---\n\n# x\n",
    ],
)
def test_a_guide_without_a_description_is_refused(root, text):
    """The agent sees one line per guide: a blank one would be a guide nobody can choose."""
    (root / "web-thing" / "SKILL.md").write_text(text)
    with pytest.raises(guides.GuideError, match="web-thing"):
        guides.index(root)


def test_a_description_is_one_line(root):
    """Each guide is one line under "Guides": a second line would read as another guide."""
    (root / "web-thing" / "SKILL.md").write_text("---\ndescription: |\n  Use when A.\n  - other: B.\n---\n")
    assert guides.index(root) == [{"name": "web-thing", "description": "Use when A. - other: B."}]


@pytest.mark.parametrize("name", ["", "nope", "../AGENTS", "web-thing/../kro-thing", ".blueprints", "WEB-THING"])
def test_read_refuses_what_is_not_a_guide_and_lists_the_valid_names(root, name):
    with pytest.raises(guides.GuideError, match="kro-thing, web-thing"):
        guides.read(name, root)


def test_read_gives_any_guide_golden_paths_included(root):
    assert "Use when A." in guides.read(" web-thing ", root)
    assert guides.read("kro-thing", root).startswith("---")


def test_read_guide_answers_json_either_way():
    assert "error" in json.loads(tools.read_guide("no-such-guide"))
    assert json.loads(tools.read_guide("storage-account"))["guide"] == "storage-account"


def test_the_new_service_guide_carries_what_left_the_core():
    """ADR-0011: what is specific to a new service lives in its guide, not in the text every request carries."""
    entry = next(e for e in guides.index() if e["name"] == "new-service")
    assert entry["description"].startswith("Use when someone asks for a new service, API, worker or repository")
    text = guides.read("new-service")
    for phrase in (
        "delivered whole",
        "review points",
        "azure_id",
        "cannot deliver it yet",
        "never in the pull request",
    ):
        assert phrase in text, phrase


def test_no_guide_names_a_team_as_a_deliverer():
    plugins = schemas.ROOT / "plugins"
    for path in [*plugins.glob("*/SKILL.md"), *(plugins / ".blueprints").glob("*.json")]:
        assert "platform team" not in path.read_text(), path


def test_no_guide_carries_the_generator_default_for_a_decision():
    """A decision without its own "otherwise" gets the generator's "stop and clarify", which can invert it."""
    for path in (schemas.ROOT / "plugins").glob("*/SKILL.md"):
        assert "Interromper e esclarecer" not in path.read_text(), path


def test_the_new_service_guide_looks_for_what_is_shared_with_no_team_filter():
    """list_instances filtered by a team shows that team only: the shared gateway is another team's."""
    text = guides.read("new-service")
    assert "with no team" in text and "filtering by the team only" not in text


def test_the_new_service_guide_adds_the_repository_to_the_same_proposal():
    """ADR-0012: the repository is a RepositoryRequest in the same pull request, from a template the agent read."""
    entry = next(e for e in guides.index() if e["name"] == "new-service")
    assert "repository" in entry["description"]
    text = guides.read("new-service")
    assert "read_template" in text and "RepositoryRequest" in text
    assert "The repository, the pipelines and the workload" not in text  # the old "not delivered yet"


def test_the_new_service_guide_delivers_the_workload_as_the_golden_path():
    """ADR-0013: the workload is a kro Workload in the same pull request; never a raw Deployment."""
    text = guides.read("new-service")
    assert "Workload" in text and "describe_kind" in text and "spec.image" in text
    assert "are not delivered yet" not in text  # the old "the workload's Kubernetes objects are not delivered yet"
    assert "The workload as a kro golden path (the next cycle)" not in text


def test_running_a_published_image_is_a_workload_alone_and_a_new_version_says_how_to_cite_what_it_kept():
    """In an eval, "run orders-api from <image>" came back once as a whole new service, repository included."""
    assert "already published" in guides.read("new-service") and "propose only its Workload" in guides.read(
        "new-service"
    )
    assert 'source "house standard"' in guides.read("workload")


def test_the_follow_up_guide_reports_and_never_acts():
    assert any(g["name"] == "follow-up" for g in guides.index())
    text = guides.read("follow-up")
    assert "request_status" in text and "Never offer to merge" in text and "data" in text
