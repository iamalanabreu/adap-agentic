"""Cluster bindings for the platform policies (docs/debt.md D10): the same scope the guard uses."""

import pytest
import yaml

from adap import bindings, guard, schemas


def _scope(binding: dict) -> set[tuple[str, str, str]]:
    rules = binding["spec"]["matchResources"]["resourceRules"]
    return {
        (g, v, r) for rule in rules for g in rule["apiGroups"] for v in rule["apiVersions"] for r in rule["resources"]
    }


def test_one_deny_binding_per_policy():
    found = bindings.bindings()
    names = {p["metadata"]["name"] for p in guard.load_policies()}
    assert {b["spec"]["policyName"] for b in found} == names
    assert all(
        b["kind"] == "ValidatingAdmissionPolicyBinding" and b["spec"]["validationActions"] == ["Deny"] for b in found
    )


def test_characteristic_policy_binds_only_kinds_with_the_field():
    tags = next(b for b in bindings.bindings() if b["spec"]["policyName"] == "adap-required-tags")
    scope = _scope(tags)
    with_tags = [k for k in schemas.index().values() if guard._schema_has(k.schema, "spec.tags")]
    without = [k for k in schemas.index().values() if not guard._schema_has(k.schema, "spec.tags")]
    assert with_tags and without
    assert all(
        (k.api_version.rpartition("/")[0], k.api_version.rpartition("/")[2], k.plural) in scope for k in with_tags
    )
    assert not any(
        (k.api_version.rpartition("/")[0], k.api_version.rpartition("/")[2], k.plural) in scope for k in without
    )


def test_without_the_kubernetes_schemas_bindings_refuse_instead_of_binding_nothing(monkeypatch, tmp_path):
    """An empty resourceRules list does not constrain matching: the baseline would reach every object."""
    monkeypatch.setattr(schemas, "kubernetes_dir", lambda: tmp_path / "missing")
    with pytest.raises(SystemExit, match="python -m adap.schemas"):
        bindings.bindings()


def test_a_policy_that_matches_no_type_is_refused():
    policy = next(p for p in guard.load_policies() if p["metadata"]["name"] == "adap-workload-baseline")
    with pytest.raises(SystemExit, match="adap-workload-baseline"):
        bindings.bindings(kinds=schemas.index(), policies=[policy])


def test_never_binds_core_kubernetes_resources():
    """Only the pod-template rule reaches Kubernetes' own types, and only the workload ones in apps."""
    for binding in bindings.bindings():
        groups = {g for (g, _, _) in _scope(binding)}
        allowed = {"apps"} if binding["spec"]["policyName"] == "adap-workload-baseline" else set()
        assert "" not in groups
        assert all(g in allowed or g == "kro.run" or g.endswith(".azure.com") for g in groups)


@pytest.mark.skipif(not schemas.kubernetes_dir().exists(), reason="Kubernetes OpenAPI not downloaded")
def test_the_workload_baseline_binds_every_pod_template_type():
    baseline = next(b for b in bindings.bindings() if b["spec"]["policyName"] == "adap-workload-baseline")
    assert {("apps", "v1", r) for r in ("deployments", "statefulsets", "daemonsets")} <= _scope(baseline)


def test_cli_prints_yaml_documents(capsys):
    bindings.main()
    docs = [d for d in yaml.safe_load_all(capsys.readouterr().out) if d]
    assert len(docs) == len(guard.load_policies())
