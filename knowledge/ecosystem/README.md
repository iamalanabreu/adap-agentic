# knowledge/ecosystem/

The platform's ecosystem ([ADR-0008](../../docs/adr/0008-platform-ecosystem-as-knowledge.md)): the components that exist and can be asked for at any time, as knowledge the agent starts with. Validated by [`contracts/ecosystem.schema.json`](../../contracts/ecosystem.schema.json) and read by the `list_components` tool.

- **In:** `conventions.yaml` (environments, region codes, name pattern) and one file per domain. Each component has an `id`, what it is, its types (`group` and `kind`, golden path first), name pattern, how many there are (`per`), what it `needs` and its `delivery`: `adap` (the agent proposes it) or `outside` (with who delivers it).
- **Out:** manifests, API versions and field values (schema, policies and `knowledge/standards/`), and anything specific to one organization: its products, services, topics and databases go in a private folder named by `ADAP_ECOSYSTEM_EXTRA`, in this same format.
- **How:** change a file, run `pytest -q tests/test_ecosystem.py`. A type that the pinned ASO version does not have fails the test: mark the component `outside` or update `platform/crds.lock.json`.
