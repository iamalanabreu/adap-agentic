# contracts/

Versioned JSON Schemas for what crosses ADAP's boundaries ([ADR-0004](../docs/adr/0004-versioned-contracts.md)).

- **In:** `proposal.schema.json` (what the agent hands to `open_gitops_pr`: the request as data, manifests, choices with sources, reviewer points) `standard.schema.json` (a house standard note in `knowledge/standards/`) `ecosystem.schema.json` (the platform's conventions and components in `knowledge/ecosystem/`) and `repository-request.schema.json` (ADAP's own kind `adap.io/v1alpha1 RepositoryRequest`, carried out by the platform's automation after the merge). A contract with an `x-adap-kind` key is one of ADAP's own kinds: the type index, the guard and `list_kinds` read it like any other type.
- **Out:** resource schemas (they come from the pinned ASO CRDs), platform rules (`platform/policies/`), code.
- **How:** `adap/contracts.py` validates against these files; a change here is a contract change and needs a test in `tests/test_contracts.py`.
