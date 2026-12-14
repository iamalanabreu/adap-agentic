"""The Kubernetes types the workload golden path creates, from the official OpenAPI at a pinned version."""

import hashlib

import httpx
import pytest

from adap import schemas

DOWNLOADED = schemas.kubernetes_dir().exists()


def test_a_download_whose_sha256_does_not_match_is_refused(tmp_path):
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b"tampered")))
    target = tmp_path / "doc.json"
    with pytest.raises(ValueError, match="sha256"):
        schemas.download("https://example.com/doc.json", "0" * 64, target, client=client)
    assert not target.exists()


def test_a_download_whose_sha256_matches_is_kept(tmp_path):
    body = b'{"ok": true}'
    client = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200, content=body)))
    target = tmp_path / "doc.json"
    schemas.download("https://example.com/doc.json", hashlib.sha256(body).hexdigest(), target, client=client)
    assert target.read_bytes() == body


def test_the_lock_pins_each_document_by_url_and_sha256():
    lock = schemas.KUBERNETES_LOCK
    assert lock["kubernetes_version"].startswith("v1.")
    assert {d["file"] for d in lock["documents"]} == {"api__v1_openapi.json", "apis__apps__v1_openapi.json"}
    for doc in lock["documents"]:
        assert doc["url"].startswith("https://raw.githubusercontent.com/kubernetes/kubernetes/")
        assert lock["kubernetes_version"] in doc["url"] and len(doc["sha256"]) == 64


@pytest.mark.skipif(not DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
def test_the_workload_types_load_with_their_references_inlined():
    kinds = schemas.load_kubernetes()
    assert set(kinds) == {
        ("v1", "ServiceAccount"),
        ("v1", "Service"),
        ("v1", "ConfigMap"),
        ("apps/v1", "Deployment"),
        ("apps/v1", "StatefulSet"),
        ("apps/v1", "DaemonSet"),
    }
    deployment = kinds[("apps/v1", "Deployment")]
    assert deployment.plural == "deployments" and deployment.namespaced
    pod = deployment.schema["properties"]["spec"]["properties"]["template"]["properties"]["spec"]
    assert pod["properties"]["containers"]["type"] == "array"
    assert "$ref" not in str(deployment.schema)


@pytest.mark.skipif(not DOWNLOADED, reason="Kubernetes OpenAPI not downloaded (python -m adap.schemas)")
def test_the_agent_still_cannot_propose_kubernetes_types():
    assert ("apps/v1", "Deployment") not in schemas.index()
