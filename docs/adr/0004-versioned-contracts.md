# ADR-0004: versioned contracts for what crosses ADAP's boundaries

- **Status:** proposed (2026-12-06), waiting for the owner's review
- **Relates to:** [ADR-0002](0002-policy-lock-at-output.md) (policy lock) and [ADR-0003](0003-knowledge-base-with-citations.md) (knowledge with citations)

## Context

ADR-0002 dropped the per-resource request catalog: resource schemas come from the pinned ASO
CRDs and rules from CEL policies. What was still loose is ADAP's own data: the request reached
the PR as free text (`justification`), choices and reviewer points were checked by hand-written
code, and the house standard notes of ADR-0003 had a folder but no format.

## Decision

1. **Contracts are JSON Schemas in `contracts/`** (Draft 2020-12, closed objects, bounded
   strings), versioned with the code and checked by `adap/contracts.py`:
   - `proposal.schema.json`: what the agent hands to `open_gitops_pr`. The request is data
     (`summary`, `team`, `environment`, `channel`, optional `ticket`, `confirmed: true`), plus
     the manifests, each choice with its source and the reviewer points.
   - `standard.schema.json`: a house standard note in `knowledge/standards/<group>/<kind>.yaml`
     (defaults by field path, particularities with source, what to ask first, the reviewed PR).
2. **What a schema cannot say stays in code**, next to the contract check: every manifest's
   namespace is the request's team, official-docs URLs are on the fixed list, a "house standard"
   choice needs a golden path or a note.
3. **A house standard is a golden path or a valid note.** `describe_kind` returns the note;
   a PR whose kinds all have one does not get `adap/no-standard`. A note that breaks the
   contract is refused, never half-read.
4. **Resource-level schemas are not contracts.** They stay the pinned CRDs; no request
   templates per resource or family.

## Consequences

- The PR shows the confirmed request as data (team, environment, channel, ticket), so a reviewer
  and later automation (the house-note PRs of ADR-0003) can read it without parsing prose.
- Changing a contract is a reviewed change with a test in `tests/test_contracts.py`.
- `open_gitops_pr` changes signature: `justification` becomes `request`.

## Alternatives

- **Keep free text:** no structure for the house-note automation, and nothing ties the PR to a team.
- **Request templates per family:** brings back the catalog ADR-0002 dropped.
