"""The ADAP agent: free to read, a single write door."""

import ast
import json
from pathlib import Path
from typing import Any

from adap import tools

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
    assert "error" in json.loads(tools.open_gitops_pr([wrong], "x", [{"choice": "x", "source": "assumption"}]))
    assert "error" in json.loads(tools.read_docs("https://example.com/page"))


def test_agent_has_only_reads_and_one_write():
    names = {t.__name__ for t in tools.TOOLS}
    assert names == {
        "list_kinds",
        "describe_kind",
        "list_policies",
        "read_docs",
        "validate_manifests",
        "open_gitops_pr",
    }
    assert tools.open_gitops_pr not in tools.READ_TOOLS


def test_agent_uses_only_tools_and_gets_no_skills():
    """Importing the agent needs Postgres; the wiring is checked in the source."""
    source = (Path(__file__).resolve().parents[1] / "agents" / "adap.py").read_text()
    call = next(
        n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Agent"
    )
    kwargs = {k.arg: ast.unparse(k.value) for k in call.keywords}
    assert kwargs["tools"] == "list(TOOLS)"
    assert "skills" not in kwargs  # Agno's skill loader runs scripts
