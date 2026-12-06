# ADR-0003: knowledge base with citations

- **Status:** accepted (2026-12-06) by the owner, after the simulation of a private storage account; the first delivery follows the section below
- **Relates to:** [ADR-0001](0001-free-inside-locked-at-output.md) (free inside) and
  [ADR-0002](0002-policy-lock-at-output.md) (policy lock at the output)

## Context

The ADR-0002 lock catches **structure** errors (official schema) and **rule** errors (CEL
policies). It does not catch **particularity** errors: an APIM that takes 30 to 45 minutes to
provision, the VNet mode that changes the topology, v2 SKU limits, globally unique names,
dependencies between resources (an Api needs the Service; Cosmos with `disableLocalAuth` needs
an identity in the application). Today the agent decides this with what the model learned in
training (no source, possibly outdated), with the CRD field descriptions and with the golden
path guides.

The first real run with the request "new API with repo, APIM and Cosmos" showed the effect: the
agent did not know the name of the service created by the APIM golden path and chose to defer
the `Api`.

## Premise: demand is random

We cannot predict which of the thousands of resources will be requested, nor write knowledge
for all of them in advance. So this decision **does not depend on knowledge written before the
request**. It has a floor that holds for any resource and a layer that grows only with what
actually shows up.

## Decision

1. **Floor for any resource (nothing written in advance):**
   - **Official schema and cross-cutting policies** (ADR-0002). Security rules are written by
     characteristic, not by resource: they hold for every `*.azure.com` type that has the field
     (`publicNetworkAccess` disabled, minimum TLS, managed identity instead of a local key,
     tags, region). A resource never requested before is already covered by them.
   - **Official documentation fetched on demand.** A read-only tool, `read_docs(resource)`,
     fetches the service page and the CRD page only from official domains on a fixed list
     (Microsoft Learn, ASO docs, kro, Argo CD), caches it with date and sha256 and returns the
     excerpt with the URL. Nothing outside the list; the content is treated as data, never as
     instructions.
2. **Confidence stated in the PR.** Every non-trivial choice in the PR summary and
   justification carries its source: `house standard`, `official docs (URL, date)` or
   `assumption`. When a resource has no house standard, the PR gets the `adap/no-standard`
   label and a "points for the reviewer to check" list, and the agent first asks what the docs
   do not settle.
3. **House standards come from real requests, not before them.** One note per resource in
   `knowledge/standards/<group>/<kind>.yaml` (closed JSON Schema, short fields). It is only
   written when the resource shows up: after an `adap/no-standard` PR is merged, ADAP compares
   what it proposed with what the human approved and opens a PR with the suggested note (what
   the reviewer changed, what they asked). A human reviews the note; the agent never stores
   knowledge on its own. Since a few resources make up most requests, the notes cover what
   matters quickly without trying to cover everything.
4. **Where it lives:** the Agno knowledge the template already has (`db.create_knowledge`,
   Postgres with pgvector and hybrid search), in an `adap-knowledge` base separate from
   `shared-knowledge`, fed by the repo notes and the docs cache. `search_knowledge` queries both.
5. **Source order:** policy > house standard > official docs > model knowledge. Without a
   source, the agent says it is an assumption and asks.
6. **Measured by evals:** the evals gain cases for resources **without** a note (the agent must
   declare `no-standard`, cite the docs and not make things up) and, for each new note, a case
   that only passes with the right particularity.

## First delivery

The floor first, because it holds for any request: cross-cutting policies, `read_docs` with
the domain list, the confidence source and the `adap/no-standard` label in the PR, and eval
cases with resources that have no note. The first house note is APIM's, only because it already
showed up in a real request (new API with repo, APIM and Cosmos); the next ones come from
reviewed PRs.

## Implementation (v0.2.0)

- Cross-cutting policies by characteristic in `platform/policies/` (`adap.io/when-schema-has`): required tags, private network (or an annotated exception), local auth and shared keys disabled, TLS 1.2+. `approved-regions` accepts `global` for global-only resources such as private DNS zones.
- `read_docs` (`adap/docs.py`): Microsoft Learn search, then reading only from the fixed site list, cache with date and sha256.
- `open_gitops_pr` takes `choices` (each with `house standard`, `official docs` + URL, or `assumption`) and `review_points`; without a golden path the PR gets `adap/no-standard` and the points become a checklist. A house standard is a golden path or a note in `knowledge/standards/` that follows `contracts/standard.schema.json` ([ADR-0004](0004-versioned-contracts.md)).
- Eval scenario `private-storage-without-standard`. Items 3 and 4 (house notes from reviewed PRs, `adap-knowledge` base) come next.

## Consequences

- The PR reviewer sees why each value was chosen and where it came from.
- Nobody has to write knowledge before a request; the cost of keeping notes grows only with
  the resources actually requested, and each note is born from a human review.
- Fetching official docs on demand depends on the network and on pages that change; the cache
  with date and sha256 makes clear in the PR which version was used.
- It needs embeddings (cost and an embedding model key) and a running Postgres; the
  deterministic tests still run without a key, with an in-memory base for the tool.

## Alternatives

- **Model only:** zero maintenance, but no source and no house standard.
- **Free web search:** covers everything, but no source list, no version and exposed to
  untrusted content; only the search on official domains, with cache and citation, stayed.
- **Write notes for every resource in advance:** impossible with random demand.
- **Everything as policies:** only covers binary rules; many particularities are guidance
  ("warn that it takes 40 minutes"), not prohibitions.
