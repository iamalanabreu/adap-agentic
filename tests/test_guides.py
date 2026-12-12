"""Capability guides (ADR-0011): the platform's own text for one kind of request, read on demand."""

import json
from pathlib import Path

import pytest

from adap import guides, tools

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


def test_a_guide_without_a_description_is_refused(root):
    """The agent sees one line per guide: a blank one would be a guide nobody can choose."""
    (root / "web-thing" / "SKILL.md").write_text("# no front matter\n")
    with pytest.raises(guides.GuideError, match="web-thing"):
        guides.index(root)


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
