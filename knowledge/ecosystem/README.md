# knowledge/ecosystem/

The platform's ecosystem ([ADR-0008](../../docs/adr/0008-platform-ecosystem-as-knowledge.md)): the components that exist and can be asked for at any time, as knowledge the agent starts with. Validated by [`contracts/ecosystem.schema.json`](../../contracts/ecosystem.schema.json) and read by the `list_components` tool.

- **In:** `conventions.yaml` (environments, region codes, name pattern) and one file per domain. Each component has an `id`, what it is, its types (`group` and `kind`, golden path first), name pattern, how many there are (`per`), what it `needs` and its `delivery`, which says whether ADAP delivers it today: `adap` (the agent proposes it), `not-yet` (part of what ADAP delivers, with no path for it yet) or `never` (a secret value). The last two carry a `why`: what the component is made of and what ADAP lacks to deliver it. A `why` names no team (ADR-0011).
- **Out:** manifests, API versions and field values (schema, policies and `knowledge/standards/`), and anything specific to one organization: its products, services, topics and databases go in a private folder named by `ADAP_ECOSYSTEM_EXTRA`, in this same format.
- **How:** change a file, run `pytest -q tests/test_ecosystem.py`. A type that the pinned ASO version does not have fails the test: mark the component `not-yet` or update `platform/crds.lock.json`.
