"""The ADAP agent: free to read, a single write door."""

import json
from typing import Any

from adap import tools
from adap.authz import Requester

AKS: dict[str, Any] = {
    "apiVersion": "kro.run/v1alpha1",
    "kind": "AksCluster",
    "metadata": {"name": "payments", "namespace": "payments"},
    "spec": {
        "team": "payments",
        "environment": "hml",
        "location": "brazilsouth",
        "nodeCount": 2,
        "vmSize": "Standard_D4s_v5",
    },
}


def test_read_tools_answer():
    kinds = json.loads(tools.list_kinds("aks"))["kinds"]
    assert {"apiVersion": "kro.run/v1alpha1", "kind": "AksCluster"}.items() <= kinds[0].items()
    described = json.loads(tools.describe_kind("kro.run/v1alpha1", "AksCluster"))
    assert "nodeCount" in described["spec"]["properties"] and "# " in described["guide"]
    assert json.loads(tools.list_policies())
    assert json.loads(tools.validate_manifests([AKS]))["files"]


def test_errors_come_back_as_text_for_the_model_to_fix():
    wrong = {**AKS, "spec": {**AKS["spec"], "location": "westeurope"}}
    assert "error" in json.loads(tools.describe_kind("x/v1", "Nothing"))
    assert "approved region" in json.loads(tools.validate_manifests([wrong]))["error"]
    assert "error" in json.loads(tools.open_gitops_pr([wrong], {}, [{"choice": "x", "source": "assumption"}]))
    assert "error" in json.loads(tools.read_docs("https://example.com/page"))


def test_inventory_errors_come_back_as_text(monkeypatch):
    monkeypatch.setenv("GITOPS_REPO", "not a repo")
    monkeypatch.setenv("GITOPS_TOKEN", "t")
    assert "error" in json.loads(tools.list_instances("payments"))


def test_status_errors_come_back_as_text(monkeypatch):
    monkeypatch.setenv("GITOPS_REPO", "not a repo")
    monkeypatch.setenv("GITOPS_TOKEN", "t")
    assert "error" in json.loads(tools.request_status("payments", "orders-api"))
    requester: Requester = {"sub": "u1", "teams": ["checkout"]}
    assert (
        "may not ask for team"
        in json.loads(tools.request_status("payments", "orders-api", requester=requester))["error"]
    )


def test_agent_has_only_reads_and_one_write():
    names = {t.__name__ for t in tools.TOOLS}
    assert names == {
        "list_components",
        "list_kinds",
        "describe_kind",
        "read_guide",
        "read_template",
        "list_policies",
        "read_docs",
        "validate_manifests",
        "list_instances",
        "request_status",
        "open_gitops_pr",
    }
    assert tools.open_gitops_pr not in tools.READ_TOOLS
