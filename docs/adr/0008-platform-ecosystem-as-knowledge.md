# ADR-0008: the platform ecosystem is knowledge the agent starts with

- **Status:** accepted (2026-12-12, owner)
- **Relates to:** [ADR-0002](0002-policy-lock-at-output.md) (no per-resource request catalog),
  [ADR-0003](0003-knowledge-base-with-citations.md) (knowledge with a source),
  [ADR-0004](0004-versioned-contracts.md) (contracts), [ADR-0005](0005-agent-structure.md)
  (this ADR adds an eighth tool) and [ADR-0006](0006-gitops-repo-is-the-catalog.md) (what was
  delivered)

## Context

ADAP could already propose any ASO type. It did not know the platform. Asked for "what a new
service needs" or "what can my team request", it had only the list of 293 types and three
golden paths. It did not know that an environment here has a hub network, private endpoints for
every data service, one message broker per environment, an external and an internal API
gateway, or how any of these are named. That knowledge was in people's heads and in reports.

A portal answers this with templates: one form per component. ADR-0002 dropped that, and it
stays dropped. What was missing is not a template per component, but the knowledge that the
components exist, belong together and can be asked for at any time.

## Decision

1. **The ecosystem is a versioned map in `knowledge/ecosystem/`**, one file per domain
   (organization, network, edge, compute, application, messaging, data, secrets, observability,
   AI module, delivery) plus `conventions.yaml` (environments, region codes, name pattern).
   Each component says what it is, the types that make it (group and kind, golden path first),
   its name pattern, how many there are, what it needs and who delivers it.
2. **Knowledge, not templates.** The map has no manifest, no API version and no field value.
   The version comes from the pinned type index, the fields from the schema, the rules from the
   policies and the defaults from the house standards. The guard is unchanged: nothing is
   accepted because the map lists it. A component in the map is not a house standard, so a
   proposal for it still gets `adap/no-standard` until a note is reviewed (ADR-0003).
3. **Two kinds of delivery.** `adap`: the agent proposes it as ASO or kro manifests.
   `outside`: the agent knows it exists and says who delivers it and why, and does not improvise
   a manifest. Outside today: what is not an Azure resource (the CDN and WAF, the application
   secrets vault, repositories and pipelines), secret values, plain Kubernetes objects
   (workloads, namespaces, Argo CD Applications, ExternalSecrets) and the few Azure resources
   the pinned ASO version has no type for.
4. **A contract and a test keep it true.** `contracts/ecosystem.schema.json` checks the format.
   `tests/test_ecosystem.py` checks that every type of a component ADAP delivers exists in the
   pinned ASO CRDs or in a golden path, so the map cannot drift from what can be proposed.
5. **One read-only tool, `list_components(query)`** (`adap/ecosystem.py`, domain layer). With
   no query it gives every domain and component in one line each. With a query it gives the
   details, with each type in the version to propose.
6. **A source the agent can cite.** A choice in `open_gitops_pr` may have the source
   `platform ecosystem` with the component's id (a name that follows the convention, a
   dependency the component needs). The guard refuses an id that is not in the map. Source
   order: policy > house standard > platform ecosystem > official docs.
7. **Organization-specific components stay out of this repository.** The core map is generic.
   An organization lists its own products, services, topics and databases in files of the same
   format in a private folder named by `ADAP_ECOSYSTEM_EXTRA`. This repository is public and
   may not hold them.

## Consequences

- The agent answers "what exists here", "what can I ask for" and "what does a new service take"
  from one reviewed source, and tells apart what it delivers from what someone else delivers.
- Of the 70 components in the core map, ADAP delivers 44. The other 26 are known and explained.
- Amends ADR-0005: the toolkit has eight functions, seven reads and one write.
- Names follow the convention because the agent proposes them, not because the guard checks
  them. A naming policy is possible later (`docs/debt.md`).
- Bringing application workloads into ADAP is a separate decision: a kro golden path for a
  service (Deployment, Service, Ingress, autoscaler, ExternalSecret) would do it without
  widening the guard.
- The map is reviewed like code. A component that is wrong here misleads every request, so a
  change needs the same review as a policy.

## Alternatives

- **One golden path per component:** this is the template catalog ADR-0002 dropped; 44 RGDs to
  maintain before anyone asked for them.
- **Put it in the prompt:** not versioned as data, not testable against the schema, and paid
  for in every request.
- **A vector knowledge base:** no exact source to cite and nothing to test (ADR-0003 already
  chose tools with sources).
