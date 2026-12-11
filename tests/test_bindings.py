"""Cluster bindings for the platform policies (docs/debt.md D10): the same scope the guard uses."""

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


def test_never_binds_core_kubernetes_resources():
    groups = {g for b in bindings.bindings() for (g, _, _) in _scope(b)}
    assert "" not in groups and all(g == "kro.run" or g.endswith(".azure.com") for g in groups)


def test_cli_prints_yaml_documents(capsys):
    bindings.main()
    docs = [d for d in yaml.safe_load_all(capsys.readouterr().out) if d]
    assert len(docs) == len(guard.load_policies())
