"""The calls and fields the delivery layer reads exist in the Argo CD API at the pinned version."""

import pytest
from test_status import APPLICATION

from adap import schemas

pytestmark = pytest.mark.skipif(
    not schemas.argocd_path().exists(), reason="Argo CD API not downloaded (python -m adap.schemas)"
)


def test_the_calls_the_status_makes_exist_in_the_pinned_api():
    paths = schemas.load_argocd()["paths"]
    wanted = {p["name"] for p in paths["/api/v1/applications/{name}/resource"]["get"]["parameters"]}
    assert {"namespace", "resourceName", "version", "group", "kind", "project"} <= wanted
    assert "get" in paths["/api/v1/applications"]


def test_the_fake_application_only_uses_fields_the_pinned_api_has():
    defs = schemas.load_argocd()["definitions"]

    def fields(name: str) -> set[str]:
        return set(defs[name]["properties"])

    assert set(APPLICATION["spec"]) <= fields("v1alpha1ApplicationSpec")
    assert set(APPLICATION["spec"]["source"]) <= fields("v1alpha1ApplicationSource")
    assert set(APPLICATION["status"]) <= fields("v1alpha1ApplicationStatus")
    assert set(APPLICATION["status"]["sync"]) <= fields("v1alpha1SyncStatus")
    assert set(APPLICATION["status"]["operationState"]) <= fields("v1alpha1OperationState")
    assert "retryCount" in fields("v1alpha1OperationState")  # read for a sync Argo CD keeps retrying
    assert all(set(r) <= fields("applicationv1alpha1ResourceStatus") for r in APPLICATION["status"]["resources"])


def test_the_live_object_answer_is_a_manifest_string():
    """The fake answers `{"manifest": "<json>"}` for a resource, as the pinned API describes it."""
    api = schemas.load_argocd()
    answer = api["paths"]["/api/v1/applications/{name}/resource"]["get"]["responses"]["200"]["schema"]["$ref"]
    assert api["definitions"][answer.rpartition("/")[2]]["properties"] == {"manifest": {"type": "string"}}
