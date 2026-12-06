# contracts/

Versioned JSON Schemas for what crosses ADAP's boundaries ([ADR-0004](../docs/adr/0004-versioned-contracts.md)).

- **In:** `proposal.schema.json` (what the agent hands to `open_gitops_pr`: the request as data, manifests, choices with sources, reviewer points) and `standard.schema.json` (a house standard note in `knowledge/standards/`).
- **Out:** resource schemas (they come from the pinned ASO CRDs), platform rules (`platform/policies/`), code.
- **How:** `adap/contracts.py` validates against these files; a change here is a contract change and needs a test in `tests/test_contracts.py`.
