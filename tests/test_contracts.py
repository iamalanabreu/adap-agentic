"""Versioned contracts (ADR-0004): the schemas are valid and house standards are read only when they follow theirs."""

import json

import pytest
import yaml

from adap import contracts, gitops, tools
from adap.guard import GuardError

NOTE = {
    "apiVersion": "resources.azure.com/v1api20200601",
    "kind": "ResourceGroup",
    "summary": "One resource group per team and environment.",
    "defaults": {"spec.location": "brazilsouth"},
    "particularities": [{"text": "Deleting the group deletes everything in it.", "source": "review"}],
    "ask_before": ["Is there already a group for this team and environment?"],
    "reviewed_in": "https://github.com/my-org/gitops/pull/1",
}
RG = {
    "apiVersion": "resources.azure.com/v1api20200601",
    "kind": "ResourceGroup",
    "metadata": {"name": "finance-hml", "namespace": "finance"},
    "spec": {"location": "brazilsouth", "tags": {"team": "finance", "environment": "hml"}},
}
REQUEST = {
    "summary": "Resource group for finance in hml.",
    "team": "finance",
    "environment": "hml",
    "channel": "ticket",
    "ticket": "OPS-1",
    "confirmed": True,
}


@pytest.fixture
def standards(tmp_path, monkeypatch):
    monkeypatch.setattr(contracts, "STANDARDS", tmp_path)
    return tmp_path


def write(root, note):
    path = root / "resources.azure.com" / "resourcegroup.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(note))


@pytest.mark.parametrize("name", ["proposal", "standard", "repository-request"])
def test_contract_files_are_valid_schemas(name):
    assert contracts.errors(name, {})  # check_schema passed; an empty object is not a valid document


def test_repo_standards_follow_the_contract():
    for path in contracts.STANDARDS.glob("*/*.yaml"):
        assert not contracts.errors("standard", yaml.safe_load(path.read_text())), path


def test_without_note_there_is_no_standard(standards):
    assert contracts.standard("resources.azure.com/v1api20200601", "ResourceGroup") is None
    assert json.loads(tools.describe_kind("resources.azure.com/v1api20200601", "ResourceGroup")).get(
        "house_standard"
    ) in (None, {})  # the bundle may be missing in a fresh clone; then the kind is unknown


def test_note_makes_a_house_standard_and_drops_the_label(standards, monkeypatch):
    write(standards, NOTE)
    note = contracts.standard("resources.azure.com/v1api20200601", "ResourceGroup")
    assert note is not None and note["summary"] == NOTE["summary"]
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    choices = [{"choice": "brazilsouth", "source": "house standard"}]
    result = gitops.propose([RG], REQUEST, choices)
    assert result["labels"] == [] and "via ticket (OPS-1)" in result["body"]


@pytest.mark.parametrize(
    "note",
    [
        {**NOTE, "kind": "Other"},
        {**NOTE, "defaults": {"location": "x"}},
        {**NOTE, "reviewed_in": "nowhere"},
        {**NOTE, "extra": 1},
    ],
)
def test_broken_note_is_never_half_read(standards, note):
    write(standards, note)
    with pytest.raises(ValueError, match="invalid house standard"):
        contracts.standard("resources.azure.com/v1api20200601", "ResourceGroup")


def test_house_standard_choice_needs_a_note(standards):
    with pytest.raises(GuardError, match="no house standard"):
        gitops.propose([RG], REQUEST, [{"choice": "brazilsouth", "source": "house standard"}], ["x"])


def test_a_choice_may_cite_a_platform_ecosystem_component():
    choice = {"choice": "name by the convention", "source": "platform ecosystem", "component": "sql-server"}
    proposal = {"request": REQUEST, "manifests": [RG], "choices": [choice], "review_points": ["check"]}
    assert contracts.errors("proposal", proposal) == []


def test_a_choice_may_cite_a_platform_policy_by_name():
    choice = {"choice": "TLS 1.2 minimum", "source": "platform policy", "policy": "adap-minimum-tls"}
    proposal = {
        "request": {"summary": "x", "team": "t", "environment": "hml", "channel": "chat", "confirmed": True},
        "manifests": [{"apiVersion": "v", "kind": "K", "metadata": {"name": "n", "namespace": "t"}}],
        "choices": [choice],
        "review_points": [],
    }
    assert not [e for e in contracts.errors("proposal", proposal) if "choices" in e]
