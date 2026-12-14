"""The platform ecosystem (ADR-0008): what exists and how it is named, as knowledge the agent starts with."""

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from adap import ecosystem, schemas, tools

DOMAIN: dict[str, Any] = {
    "domain": "payments",
    "title": "Payments product",
    "components": [
        {
            "id": "ledger-database",
            "what": "Relational database of the ledger.",
            "kinds": [{"group": "sql.azure.com", "kind": "ServersDatabase"}],
            "per": "environment",
            "needs": ["sql-server"],
            "delivery": "adap",
        }
    ],
}


def folder(tmp_path: Path, *documents: dict) -> Path:
    for i, document in enumerate(documents):
        (tmp_path / f"{i}.yaml").write_text(yaml.safe_dump(document))
    return tmp_path


def test_the_core_covers_the_platform_and_follows_its_contract():
    core = ecosystem.load()
    assert set(core["conventions"]) == {"environments", "regions", "naming"}
    domains = {c["domain"] for c in core["components"]}
    assert domains >= {"organization", "network", "edge", "compute", "messaging", "data", "secrets", "observability"}
    ids = {c["id"] for c in core["components"]}
    assert {"private-endpoint", "kubernetes-cluster", "api-gateway", "topic", "sql-database", "key-vault"} <= ids


def test_every_component_adap_delivers_is_made_of_types_it_can_propose():
    """The map cannot drift from the schema: a kind that left the pinned ASO version fails here.

    ADAP's own kinds and the golden paths are checked always; ASO kinds only with the CRDs downloaded.
    """
    known = {(api_version.split("/")[0], kind) for api_version, kind in schemas.index()}
    offline = schemas.bundle_path().exists()
    for component in ecosystem.load()["components"]:
        if component["delivery"] == "adap":
            kinds = [k for k in component["kinds"] if offline or not k["group"].endswith(".azure.com")]
            missing = [k for k in kinds if (k["group"], k["kind"]) not in known]
            assert not missing, f"{component['id']}: {missing}"


def test_repositories_and_their_pipelines_are_delivered_by_adap():
    """ADR-0012: the repository is a request in the GitOps repository; the pipelines come with its template."""
    components = {c["id"]: c for c in ecosystem.load()["components"]}
    for part in ("source-repository", "ci-pipeline", "cd-pipeline"):
        assert components[part]["delivery"] == "adap", part
        assert components[part]["kinds"] == [{"group": "adap.io", "kind": "RepositoryRequest"}], part
    assert components["pipeline-identity"]["delivery"] == "not-yet"
    assert "by hand" in components["pipeline-identity"]["why"]


def test_it_is_knowledge_not_templates():
    """No manifest, no version and no field value: those stay with the schema, the policies and the standards."""
    text = "".join(path.read_text() for path in ecosystem.CORE.glob("*.yaml"))
    assert "apiVersion" not in text and "spec:" not in text


@pytest.mark.parametrize(
    ("change", "error"),
    [
        ({"extra": 1}, "0.yaml: Additional properties"),
        # A private file written before ADR-0011: the error names the file and the value to rename.
        ({"components": [{**DOMAIN["components"][0], "delivery": "outside"}]}, "0.yaml.*outside"),
        # Not delivered yet, but it lists kinds and gives no reason.
        ({"components": [{**DOMAIN["components"][0], "delivery": "not-yet"}]}, "0.yaml.*why"),
        ({"components": [{**DOMAIN["components"][0], "needs": ["nothing-like-this"]}]}, "needs unknown components"),
        ({"components": [DOMAIN["components"][0]] * 2}, "more than once"),
    ],
)
def test_a_file_that_breaks_the_contract_is_refused(tmp_path, monkeypatch, change, error):
    monkeypatch.setenv("ADAP_ECOSYSTEM_EXTRA", str(folder(tmp_path, {**DOMAIN, **change})))
    with pytest.raises(ValueError, match=error):
        ecosystem.load()


def test_an_organization_adds_its_own_components_outside_this_repository(tmp_path, monkeypatch):
    monkeypatch.setenv("ADAP_ECOSYSTEM_EXTRA", str(folder(tmp_path, DOMAIN)))
    components = {c["id"]: c for c in ecosystem.load()["components"]}
    assert components["ledger-database"]["domain"] == "payments" and "sql-server" in components


def test_the_overview_lists_every_domain_and_a_query_gives_the_details():
    overview = json.loads(tools.list_components())
    assert overview["conventions"]["naming"]["pattern"] and overview["total"] > 50
    data = next(d for d in overview["domains"] if d["domain"] == "data")
    assert {"id": "sql-server", "what": "Managed SQL server, one per environment.", "delivery": "adap"} in data[
        "components"
    ]
    found = json.loads(tools.list_components("sql"))["components"]
    server = next(c for c in found if c["id"] == "sql-server")
    assert server["name"] == "sql-<app>-<region>-<env>-<nnn>" and "private-endpoint" in server["needs"]
    assert {c["id"] for c in found} >= {"sql-server", "sql-elastic-pool", "sql-database"}
    not_yet = json.loads(tools.list_components("cdn-waf"))["components"][0]
    assert not_yet["delivery"] == "not-yet" and not_yet["why"] and "kinds" not in not_yet
    assert json.loads(tools.list_components("no such thing"))["components"] == []


@pytest.mark.skipif(not schemas.bundle_path().exists(), reason="ASO CRDs not downloaded (python -m adap.schemas)")
def test_a_query_gives_each_kind_in_its_newest_stable_version():
    (cluster,) = [c for c in json.loads(tools.list_components("kubernetes-cluster"))["components"]]
    golden, aso = cluster["kinds"]
    assert golden == {"apiVersion": "kro.run/v1alpha1", "kind": "AksCluster"}
    assert aso["kind"] == "ManagedCluster" and aso["apiVersion"].startswith("containerservice.azure.com/v2")
    assert "preview" not in aso["apiVersion"] and (aso["apiVersion"], "ManagedCluster") in schemas.index()


def test_a_service_is_delivered_whole_with_its_repository_and_pipelines():
    """ADR-0009: the repository and its pipelines are part of every new service, not a request to turn away."""
    components = {c["id"]: c for c in ecosystem.load()["components"]}
    assert {"source-repository", "ci-pipeline"} <= set(components["service"]["needs"])
    assert "delivered whole" in components["service"]["what"]
    for part in ("source-repository", "ci-pipeline", "cd-pipeline"):
        assert "GitHub" in components[part]["what"], part
        assert "out of ADAP's scope" not in components[part].get("why", ""), part


def test_what_the_platform_shares_is_referenced_not_created_again():
    """From a real request: a team's API goes into the existing gateway, which is not in the team's namespace."""
    gateway = next(c for c in ecosystem.load()["components"] if c["id"] == "api-gateway")
    assert "Azure resource id" in gateway["what"] and "platform team" not in gateway["what"]


def test_the_workload_is_the_golden_path_never_a_raw_deployment():
    """ADR-0013: a service or worker runs as a kro Workload; the agent never improvises a Deployment."""
    components = {c["id"]: c for c in ecosystem.load()["components"]}
    for part in ("service", "worker"):
        assert components[part]["delivery"] == "adap", part
        assert components[part]["kinds"] == [{"group": "kro.run", "kind": "Workload"}], part
    for part in ("namespace", "gitops-application"):
        assert components[part]["delivery"] == "not-yet" and "ApplicationSet" in components[part]["why"], part


def test_delivery_says_whether_adap_delivers_it_today():
    """ADR-0011: the map never says who else delivers a component, only whether ADAP does today."""
    components = ecosystem.load()["components"]
    assert {c["delivery"] for c in components} == {"adap", "not-yet", "never"}
    never = {c["id"] for c in components if c["delivery"] == "never"}
    assert never == {"origin-secret", "key-vault-content", "connection-settings"}
    for c in components:
        assert ("why" in c) == (c["delivery"] != "adap"), c["id"]
        assert ("kinds" in c) == (c["delivery"] == "adap"), c["id"]


def test_the_map_names_no_team_as_a_deliverer():
    components = ecosystem.load()["components"]
    assert not [c["id"] for c in components if "team" in c.get("why", "").lower()]
    text = "".join(path.read_text() for path in ecosystem.CORE.glob("*.yaml")).lower()
    assert "platform team" not in text and "service's team" not in text
