# ADR-0006: the GitOps repository is the catalog

- **Status:** accepted (2026-12-12, owner)
- **Relates to:** [ADR-0001](0001-free-inside-locked-at-output.md) (free inside, locked at the output),
  [ADR-0002](0002-policy-lock-at-output.md) (no per-resource request catalog) and
  [ADR-0005](0005-agent-structure.md) (agent structure; this ADR adds a seventh tool)

## Context

ADAP replaces a portal-based IDP (a Backstage-style one) for resource delivery. It already covers
the request: any ASO type or golden path, no forms, policy at the output. It does not cover what
comes after the request. The agent opens a draft PR and forgets it. It cannot say what a team
already has or what is waiting for approval, so it can propose the same resource twice. In a
portal, the software catalog answers those questions.

A separate catalog (a database table, or a portal catalog fed by `catalog-info.yaml` files) would
be a second source of truth that drifts from what Argo CD applies. ADAP already has one source:
the GitOps repository, where `adap/guard.py` writes every manifest at a fixed path.

## Decision

1. **The GitOps repository is the catalog.** No portal, no catalog database, no catalog file
   per resource.
   - **Delivered:** a file `instances/<team>/<group>/<kind>-<name>.yaml` on the base branch
     (`GITOPS_BASE`). The path alone gives the team, the API group, the kind (lowercase) and the
     name. Kubernetes kinds have no `-`, so the name is everything after the first `-`.
   - **Pending:** an open pull request whose branch starts with `adap/proposal-`, as
     `adap/gitops.py` opens it. Its files give the team and the resources.
2. **One read-only tool, `list_instances(team_name, kind)`** (the argument was `team` until
   [ADR-0007](0007-team-authorization.md) found that Agno hides that name from the model), backed by `adap/inventory.py` (domain
   layer, no Agno). It reads the tree and the open pull requests through the GitHub API with the
   same `GITOPS_REPO` and `GITOPS_TOKEN` as the write, and only sends `GET` requests. Without
   them it returns an empty, simulated inventory, as the write does. Errors come back as
   `{"error": ...}` (ADR-0005).
3. **The agent checks the inventory before it proposes.** If the resource already exists or is
   pending, it says so and does not propose it again. Changing an existing resource (day-2) is
   not supported yet.
4. **The module is `inventory.py`, not `catalog.py`**, so it is not confused with the request
   catalog that ADR-0002 dropped. This is an inventory of what exists, not a list of what may be
   requested.
5. **No ownership labels yet.** The team is the path and the namespace. Who asked
   (`requested-by`) needs the requester's identity, which is the next decision (per-team
   authorization, `docs/debt.md` D08).

## Consequences

- The agent can answer "what does my team have?" and "is my request still waiting?" from the
  same source Argo CD applies, so the answer cannot drift from the cluster's desired state.
- Amends ADR-0005: the toolkit has seven functions, six reads and one write. The write gate is
  unchanged. Pinned by `tests/test_agent.py` and `tests/test_agent_tools.py`.
- A file written by hand under `instances/` shows up as delivered, which is the intended behavior:
  the repository is the source, whoever wrote the file.
- The tree API truncates very large repositories. The tool then warns that the list may be
  incomplete. It reads at most 30 open proposals and warns beyond that.
- Not tested here: reading a real GitOps repository. The tests use a fake GitHub API
  (`tests/test_inventory.py`, `docs/debt.md` D15, which depends on D05).
