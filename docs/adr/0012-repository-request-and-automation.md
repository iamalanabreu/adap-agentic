# ADR-0012: a repository is a request in the GitOps repository, carried out after the merge

- **Status:** proposed (2026-12-13)
- **Relates to:** [ADR-0001](0001-free-inside-locked-at-output.md) (one write),
  [ADR-0004](0004-versioned-contracts.md) (versioned contracts),
  [ADR-0006](0006-gitops-repo-is-the-catalog.md) (the GitOps repository is the catalog),
  [ADR-0007](0007-team-authorization.md) (team authorization),
  [ADR-0009](0009-a-service-is-delivered-whole.md), whose "knowledge only" point for the
  repository this ADR replaces, and [ADR-0011](0011-one-agent-delivers-every-part.md)
- **Design:** [repository and pipeline](../superpowers/specs/2026-12-13-repository-and-pipeline-design.md)

## Context

A repository is the first thing a team asks a platform for. Until now ADAP described it and said
it was made by hand: the map marked `source-repository`, `ci-pipeline` and `cd-pipeline` as
`not-yet`. ADR-0011 made that gap ADAP's own. The owner chose to close it next, keeping the agentic
IDP premise: no portal, no form, everything from the conversation, and a human approval on GitHub
as the only human step.

The agent has one write, a draft GitOps pull request (ADR-0001). Creating a GitHub repository is a
write outside that repository.

## Decision

1. **A repository is ADAP's own kind.** `adap.io/v1alpha1 RepositoryRequest`, with
   `spec.template` (a kind of code) and `spec.description`, defined by
   `contracts/repository-request.schema.json`. A contract with `x-adap-kind` joins the same type
   index as ASO and kro, so `list_kinds`, `describe_kind`, the guard and the map treat it like any
   other type. No other field: the repository is always private.
2. **It travels in the same pull request,** at `requests/repositories/<team>/<name>.yaml`, outside
   `instances/`, which Argo CD applies. A proposal of only repository requests names no
   environment. A repository request counts as having the organization's standard (its template),
   so it gets no `adap/no-standard` label.
3. **The agent chooses the template by reading it.** A read-only tool, `read_template`, lists the
   organization's template repositories (marked as template, named `<prefix><kind>`) and reads
   one: its README and file paths. Its token has Contents and Metadata read. Without
   configuration it answers from two generic templates in `platform/repositories/templates/`.
   That makes ten tools and still one write.
4. **An automation ADAP ships carries it out after the merge.** `platform/repositories/workflow.yaml`
   runs in the GitOps repository on a push to the base branch that touches
   `requests/repositories/`. It checks out ADAP at a commit the operator pins, validates each added
   or changed file with the same contract, checks the template and the team, and creates the
   repository from the template, private, with the topics `adap` and `team-<team>`, giving the team
   `push`. It never deletes, renames or changes a repository it did not create: a name that exists
   without those topics, or that was not generated from the requested template, fails the run as a
   collision. Topics alone are a claim any repository admin can make; the template narrows the claim
   but does not close it: a member who can create repositories could still generate the same name
   from the same template and copy the topics before the merge (D20). It installs its packages with
   `--require-hashes`.
5. **The credential is a GitHub App** of the organization, with Repository creation and
   Administration write and Contents, Members and Metadata read. Its key lives in the GitOps
   repository's environment `adap-repositories`, limited to the base branch, so only a merged
   change can use it. Each run gets a one-hour installation token.
6. **One organization:** the GitOps repository's owner. The GitHub team slug is the team name of
   the identity token (ADR-0007), with an optional prefix.

## Consequences

- `source-repository`, `ci-pipeline` and `cd-pipeline` are delivered by ADAP. The pipelines come
  from the template. `pipeline-identity` (the Azure identity the CD pipeline signs in with) is
  still `not-yet`: its values are set by hand in the new repository's environment, and the agent
  says so.
- The guard stays offline. A missing template, a missing team or a name collision is found after
  the merge and fails the run, which names the file and the repository.
- The core prompt changes in one sentence (who applies after the merge); everything else about
  repositories is in the `new-service` guide.
- Day-2 changes to a repository (rename, archive, visibility, settings) are not requests ADAP
  takes yet. Internal or public visibility is out.

## Alternatives

- **The agent calls the GitHub API itself:** a second write outside the GitOps repository, with no
  pull request to review. Ruled out by ADR-0001.
- **A controller in the cluster that reconciles repositories:** more to run and operate for a
  request that happens once per service.
- **A template catalog with input schemas (a portal in disguise):** ruled out by ADR-0009 and the
  agentic IDP premise. The template is a repository the agent reads.
- **A copied script in the GitOps repository:** drift between what the agent proposes and what the
  automation accepts. Pinning ADAP's commit keeps one contract.
