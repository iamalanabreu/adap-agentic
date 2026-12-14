# ADR-0009: a new service is delivered whole, repository and pipeline included

- **Status:** accepted (2026-12-12, owner). [ADR-0011](0011-one-agent-delivers-every-part.md) replaces what this
  record says about a platform team: ADAP itself delivers the repository and the automation.
- **Relates to:** [ADR-0001](0001-free-inside-locked-at-output.md) (one write, a draft GitOps
  pull request), [ADR-0002](0002-policy-lock-at-output.md) (no per-resource request catalog) and
  [ADR-0008](0008-platform-ecosystem-as-knowledge.md) (the ecosystem as knowledge). Settles the
  direction of debt D04.

## Context

An internal developer platform hands a team a repository that is ready to use, with a pipeline
that already works, built from what the team asked for and from the organization's standards.
ADAP did not see it that way. The ecosystem map said repository and pipeline scaffolding were
"out of ADAP's scope", and debt D04 left the matter waiting for a product decision.

A real request showed the effect. Asked for "a new API on the cluster, with a repository,
behind the API gateway, on a platform that already exists", the agent proposed the gateway
resources and sent the rest away: repository, workload and pipeline were "outside ADAP, ask the
platform team". It also asked for the existing gateway as a resource in the team's namespace,
where a shared gateway never is.

The usual answer is a template catalog with a schema per template and a tool to run it. That
would fix a request format before any real request has shaped it.

## Decision

1. **A new service is one delivery.** It is made of a repository in the organization's
   standard with working pipelines, the workload, its identity and its publication in the
   gateway. The agent presents the whole delivery and says, for each part, what it takes and
   who delivers it. It does not end at "that is not ADAP".
2. **Repositories and pipelines are on GitHub**: a GitHub repository and GitHub Actions
   workflows that sign in to the cloud with a federated identity, not a stored secret.
3. **The path is a request in the GitOps repository plus a platform automation.** The request
   for a repository goes in the same draft pull request as everything else. After a human
   merges it, an automation owned by the platform team creates the repository from the
   organization's standard. The agent never creates a repository through an API: ADR-0001
   stands, with one write.
4. **For now this is knowledge only.** *Replaced by [ADR-0012](0012-repository-request-and-automation.md):
   the repository is now a request type with its contract, a read-only tool and an automation.* The map in `knowledge/ecosystem/` and the agent's prompt
   say the above. There is no template schema, no request type, no new tool and no automation
   yet. They wait for the first real requests to show what the request has to carry, so that
   the agent's core is not fixed around a guess.
5. **Until the automation exists, the agent hands over, and says so.** It asks for what the
   repository needs (name, kind of service), describes what it will have, says plainly that the
   platform team creates it for now, and names it in the pull request's review points when a
   pull request is opened for the rest. It does not improvise a manifest and does not promise a
   repository it cannot create.
6. **What the platform shares is referenced, not created again.** An existing gateway, cluster
   or registry belongs to the platform team. A team's resource points at it by its Azure
   resource id; the agent asks for that once, not for a resource in the team's namespace.

## Consequences

- The agent's answer to "a new API" covers the whole delivery and is honest about each part.
- Nothing changed in `adap/`: eight tools, the same guard and the same contracts.
- A request for a repository alone still ends with the platform team creating it. That gap is
  the automation, tracked in `docs/debt.md` (D04).
- The organization's own standards (which kinds of service exist, what each repository
  contains) are not in this public repository. They belong in the private folder named by
  `ADAP_ECOSYSTEM_EXTRA`, in the map's existing format.
- When the automation is built, the request's format gets its own decision, and the map's
  repository components move from `outside` to `adap`.

## Alternatives

- **A template catalog with a schema and a scaffolding tool now:** the classic portal answer.
  It fixes the format before real use and brings back the per-request catalog ADR-0002 dropped.
- **The agent creates the repository through the GitHub API after a confirmation in chat:** a
  second write path and a token that can create repositories, against ADR-0001.
- **A controller in the cluster that reconciles repositories:** declarative, but one more
  component for the platform team to run before anyone has asked for a repository through ADAP.
- **Leave it out of ADAP:** the agent keeps turning away the first thing a team asks a platform
  for.
