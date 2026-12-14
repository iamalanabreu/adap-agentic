"""
Cluster bindings
================

One `ValidatingAdmissionPolicyBinding` per policy in `platform/policies/`, scoped exactly as the
guard scopes it (`adap/guard.py`): the ADAP types the policy matches, and for a policy marked
`adap.io/when-schema-has` only the type versions whose schema has the field. The Kubernetes types
with a pod template (`schemas.load_kubernetes`) count too, for the rules about workloads. So the cluster
blocks at apply what the guard blocks at proposal time (docs/debt.md D10).

    python -m adap.bindings > bindings.yaml   # applied in the cluster with the policies
"""

import sys
from collections import defaultdict
from typing import Any

import yaml

from adap import guard, schemas
from adap.schemas import Kind


def bindings(
    kinds: dict[tuple[str, str], Kind] | None = None, policies: list[dict[str, Any]] | None = None
) -> list[dict[str, Any]]:
    if kinds is None:
        if not schemas.kubernetes_dir().exists():
            raise SystemExit("the pinned Kubernetes schemas are missing: run python -m adap.schemas first")
        kinds = {**schemas.index(), **schemas.load_kubernetes()}
    policies = guard.load_policies() if policies is None else policies
    out = []
    for policy in policies:
        scope: dict[tuple[str, str], set[str]] = defaultdict(set)
        for kind in kinds.values():
            if guard._matches(policy, kind):
                group, _, version = kind.api_version.rpartition("/")
                scope[(group, version)].add(kind.plural)
        operations = sorted({op for r in policy["spec"]["matchConstraints"]["resourceRules"] for op in r["operations"]})
        rules = [
            {"apiGroups": [g], "apiVersions": [v], "operations": operations, "resources": sorted(plurals)}
            for (g, v), plurals in sorted(scope.items())
        ]
        name = policy["metadata"]["name"]
        if not rules:
            # An empty resourceRules list does not constrain matching: the binding would reach every object.
            raise SystemExit(f"policy {name} matches no type: refusing a binding with no scope")
        out.append(
            {
                "apiVersion": "admissionregistration.k8s.io/v1",
                "kind": "ValidatingAdmissionPolicyBinding",
                "metadata": {"name": name},
                "spec": {"policyName": name, "validationActions": ["Deny"], "matchResources": {"resourceRules": rules}},
            }
        )
    return out


def main() -> None:
    yaml.safe_dump_all(bindings(), sys.stdout, sort_keys=False)


if __name__ == "__main__":
    main()
