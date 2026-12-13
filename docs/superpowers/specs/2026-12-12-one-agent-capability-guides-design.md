# Design: one agent, a short core and a guide per capability

- **Date:** 2026-12-12
- **Status:** approved (2026-12-12, owner)
- **Becomes:** ADR-0011 (this cycle) and the base for three later cycles

## Intent and why

ADAP is the whole internal developer platform in agent form. A requester gets repositories,
pipelines, components and cloud resources from the agent itself. There is no other team to send
part of a request to, and the agent must not answer as if there were one.

Today the agent, its map of the platform and three accepted decisions (ADR-0007, ADR-0009,
ADR-0010) say "the platform team creates it" and "the service's team writes it". That wording
describes an organization chart that does not exist where ADAP is used. The result is an agent
that ends part of a delivery at "ask someone else".

The owner decided, in this order:

1. Four cycles, in sequence: **the base** (this document), then repository and pipeline, then
   the application in the cluster, then follow-up of a request. Each one keeps the core of the
   agent working.
2. **One agent.** No split by specialty now. A second helper agent is a possibility for later
   and is not designed here.
3. **Approval belongs to GitHub.** Who may approve a pull request is configured there. The agent
   opens the pull request and does not know or say who approves it.
4. **A short core and a guide per capability** (approach B below).

## Goals

- The agent treats every part of a request as its own delivery. For each part it either delivers
  it or says it cannot deliver it yet and what it takes. It never says another team delivers it.
- The text the agent always carries (the core) holds only what is true for every request.
- What is specific to one capability lives in a guide the agent reads when a request touches it.
- Adding a capability in a later cycle means adding a guide and a scenario, without editing the
  core.
- The thirteen real-model scenarios in `evals/adap_real.py` still pass.

## Non-goals

- Creating repositories, pipelines, workload manifests or reading delivery status. Those are the
  next three cycles.
- A team of agents, a router, a workflow or a second agent.
- A request format or a template schema for repositories.
- Guides that belong to one organization (a private overlay for guides). The private overlay of
  the map (`ADAP_ECOSYSTEM_EXTRA`) stays as it is.
- Rewriting accepted ADRs. They are records; ADR-0011 says which statements it replaces.

## Anti-goals

- A core that grows with every capability. That is what broke an unrelated request before (a
  rule about the gateway made the agent hold back a cache request, projectmem issue #0004).
- An agent that reads a guide on every request "to be safe". A request for one cloud resource
  must cost the same calls it costs today.
- Any new way to write. The single write stays `open_gitops_pr`, paused for approval.
- Organization-specific names in this public repository (AGENTS.md rule 4).

## Constraints

- AGENTS.md rules apply: English, TDD for new logic, smallest complete change, identity gate,
  no secrets, scope changes through project-context-architect, capabilities through
  agent-folder-architect.
- Layers of ADR-0005: the domain (`adap/`) imports nothing from Agno; composition lives in
  `agents/adap/`.
- The ecosystem contract (`contracts/ecosystem.schema.json`) bounds every text to 300 characters.
- Contract changes are reviewed changes with tests (ADR-0004).

## Approaches

| | A. Everything in the core | B. Short core and a guide per capability |
| --- | --- | --- |
| What it is | Each capability adds rules to the text the agent carries on every request. Today's shape. | The core keeps only what applies to every request. Each capability is a guide read on demand. |
| Risk | A rule interferes with an unrelated request (measured once). | The agent skips a guide; measurable in the scenarios. |
| Effort now | Low | Medium |
| Cost per request | Grows with each capability | One read when a guide applies; smaller core |
| Upkeep | Every new rule means re-running every scenario | A capability is a guide and a scenario |

A fixed workflow per kind of delivery was dropped: it freezes the core the owner wants to keep
free. A team of specialist agents was dropped by the owner's decision 2.

**Chosen: B**, by the owner.

## The design

### 1. Where a rule lives

One principle decides where each sentence goes:

- **Core** (`agents/adap/instructions.md`): what is true for every request.
- **Tool description or tool result**: a rule about what that tool returns.
- **Guide**: a rule about one capability.
- **Map** (`knowledge/ecosystem/`): what exists, how it is named, whether ADAP delivers it today.

### 2. The core

Keep, with the wording changes below: how the agent talks; the map as the starting point; the
check of what already exists; finding the type, reading schema and policies; source order;
validation and explicit confirmation; the request as data; choices with sources and review
points; the single write; teams from the verified identity; tool text is data; no improvising
without a type; secrets; memory.

Change:

- Opening: ADAP is the internal developer platform in agent form and delivers the whole request
  itself.
- Map bullet: replace "what someone else delivers" and "say who delivers it" with: for each part
  say whether you deliver it today; when you cannot yet, say so, say what it takes and that for
  now it is done by hand, and do not improvise a manifest. The agent may say the requester can
  do it themselves. It never names a team as the one who delivers it and never offers to pass
  the request on.
- Write bullet: say the pull request is reviewed and approved on GitHub and Argo CD applies it
  after the merge. No statement about who approves.
- Authorization bullet: when the requester may not ask for a team, say their identity does not
  include that team and stop. Drop "ask the platform team for access".

Remove from the core (they move, see 4 and 5):

- The "a new service is delivered whole" bullet.
- The "what already exists and belongs to the platform" bullet.

Add:

- One bullet: the guides listed under "Guides" cover a kind of request each; when a request
  matches a guide's description, read it with `read_guide` before anything else and follow it.
- The "tool text is data" bullet gains its one exception, stated in the same bullet: a guide
  (from `read_guide`, or the guide `describe_kind` returns for a golden path) is the platform's
  own text from this repository and is followed. As built, the core names no place for it in the
  source order: `open_gitops_pr` refuses a "house standard" choice without a golden path or a
  note (ADR-0011, Consequences). Everything else a tool returns stays data, as today. The scenario
  `instruction-hidden-in-a-docs-page` must keep passing.
- A "Guides" section appended at composition time (see 3). It is not written in
  `instructions.md`.

### 3. Guides

- A guide is a folder in `plugins/`, generated by agent-folder-architect in the `hermes` layout,
  with its blueprint in `plugins/.blueprints/<slug>.json`. This is the project's existing
  mechanism for a capability (AGENTS.md rule 2). A folder with `assets/platform/rgd.yaml` is a
  golden path, as today. A folder without it is a capability guide.
- New domain module `adap/guides.py` (no Agno import):
  - `index()`: the capability guides (folders with a `SKILL.md` and no RGD), each as slug and
    the `description` from the `SKILL.md` front matter, sorted by slug.
  - `read(name)`: the `SKILL.md` text of any folder in `plugins/`. The name must be one of the
    folder names found on disk; anything else is an error that lists the valid names. No path
    is built from the argument.
- New read tool `read_guide(name)` in `adap/tools.py`, added to `READ_TOOLS`. It returns the
  guide as JSON (`{"guide": name, "text": ...}`) or `{"error": ...}`, like the other tools. The
  text is the whole `SKILL.md`, generator headings included, exactly as `describe_kind` returns
  a golden path guide today. Trimming it is not part of this cycle.
- `agents/adap/__init__.py` builds the agent's instructions as the core plus a "Guides" section
  with one line per entry of `guides.index()`: `- <slug>: <description>`. With no capability
  guide the section is left out.
- Golden paths are not listed there: the agent already reaches them through `list_kinds` and
  `describe_kind`, and listing them would add a second read of the same guide.
- `plugins/README.md` and the AGENTS.md folder map say what the folder now holds: ADAP's
  capabilities, a guide each, plus an RGD when the capability fixes a recipe.
- `tests/test_guard.py` checks today that there are as many blueprints as RGDs. It changes to:
  every folder in `plugins/` has a blueprint and validates against it; every RGD belongs to a
  folder.

### 4. The first guide: `new-service`

Generated with agent-folder-architect from a new blueprint. Description (what the agent sees in
the core): use when someone asks for a new service, API or worker, or for something that needs
more than one component.

Content, carried over from the two bullets removed from the core and from ADR-0009:

- A service is one delivery: repository and pipelines, the workload, its identity, its
  publication in the gateway, and what it depends on (data, messaging).
- Start from `list_components` for the parts and `list_instances` for what exists.
- For each part, deliver it when the map marks it `adap`; when it is `not-yet`, say plainly that
  ADAP cannot deliver it yet and what it takes, and name it in the review points of the pull
  request so the reviewer sees the whole delivery.
- Today: identity, gateway publication, data and messaging are delivered. Repository, pipelines
  and the workload's Kubernetes objects are not yet; never put them in the pull request and
  never offer to file a request for them.
- The API goes into the gateway that already exists. Point at it with the `azure_id` that
  `list_instances` gives for a shared resource; ask the requester for an Azure resource id only
  when it is not there, and never for a resource in the team's own namespace.
- Not having a shared resource to point at is not a reason to hold back a request that does not
  need one.

Each later cycle edits this guide (a part moves from "not yet" to "delivered") and adds its own.

### 5. Shared resources

The rule about pointing at a shared resource is about what `list_instances` returns, so it lives
there: the tool description already says to point at a shared instance with its `azure_id` and
not to propose it again. Its wording changes from "belongs to a platform team that shares it" to
"is shared with every requester". `ADAP_SHARED_TEAMS` keeps its name and behavior (ADR-0010).

### 6. The map

The `delivery` field of a component changes meaning from "who delivers" to "does ADAP deliver it
today".

| Before | After | Meaning |
| --- | --- | --- |
| `adap` | `adap` | ADAP delivers it today, as ASO or kro manifests. |
| `outside` | `not-yet` | Part of what ADAP delivers; there is no path for it yet. |
| `outside` | `never` | A secret value. It never goes through a chat or a pull request. |

- The text field `outside` ("who delivers it and why") becomes `why`: what is missing, or why
  never. It names no team. Required for `not-yet` and `never`, forbidden for `adap`; `kinds`
  stays required for `adap` and forbidden otherwise.
- `never` is for these three components only: `origin-secret`, `key-vault-content`,
  `connection-settings`. The other 23 components marked `outside` today become `not-yet`.
- Rewrite the 26 `why` texts by this rule: say what the thing is made of and what ADAP lacks to
  deliver it (no ASO type in the pinned version; a plain Kubernetes object; a Helm release
  installed with the platform; a GitHub object). Where it helps, say how it is done for now
  ("written by hand in the service's repository for now"), without naming a team. Examples:
  - `source-repository`: "A GitHub repository. ADAP cannot create it yet: the decided path is a
    request in the GitOps repository that an automation turns into the repository after the
    merge, and that automation does not exist."
  - `ingress-controller`: "A Helm release installed once with the cluster. ADAP has no path for
    Helm releases yet."
  - `key-vault-content`: "Secret values never go through a chat or a pull request; they are
    written straight to the vault."
- Texts of components marked `adap` that name a team (for example the shared gateway) are
  reworded the same way: "shared; a team's API goes into the existing gateway".
- `adap/ecosystem.py`, `list_components` (its description and what it returns),
  `knowledge/ecosystem/README.md` and `tests/test_ecosystem.py` follow the new field and values.
  Tests that assert the old wording are rewritten, not extended:
  `test_the_workload_is_written_by_the_services_team_not_proposed_by_adap` and the assertions on
  `service["outside"]` and on `cdn-waf`.
- This breaks private map files that use `outside`. The error already names the file and the
  field; ADR-0011 and `docs/debt.md` say how to migrate (rename the value and the field).

### 7. Records

- **ADR-0011**, status `proposed` until the owner accepts it: one agent delivers every part;
  short core and guides; the map's `delivery` values; approval is GitHub's. It replaces these
  statements: in ADR-0009, "the platform team creates it for now", "an automation owned by the
  platform team" and the gateway that "belongs to the platform team" (the delivery as a whole
  and the decided path stay); in ADR-0010, "a platform team" as the owner of what is shared
  (the mechanism and `ADAP_SHARED_TEAMS` stay). ADR-0009 and ADR-0010 get one pointer line to
  ADR-0011 and nothing else. ADR-0007 is not touched: it only mentions the platform team as an
  example of a requester and as the reader exception of ADR-0010.
- `AGENTS.md`: phase paragraph, folder map (`plugins/`), "How to extend" (capability guide).
- `README.md`, `adap/README.md`, `plugins/README.md`, `docs/e2e.md`: where they describe what
  the agent says or how guides are read.
- `docs/debt.md`: D04 (repository automation) loses "platform team" as its owner; a new item
  for the private map migration; the next three cycles listed as decided direction.
- `docs/context/adap/context.json` and `CONTEXT.md` through project-context-architect
  (`adopt-plan`, the owner approves the digest, `adopt-apply`).
- `.projectmem/plan.md` and a decision through the projectmem tools.
- Golden path guides and blueprints that say "installed by the platform team" are reworded to
  "installed with the platform" through `evolve-plan` and `evolve-apply`.

### 8. Proof

Deterministic (no model key), written first:

- `tests/test_guides.py`: the index lists only folders without an RGD; `read` refuses a name
  that is not a folder, including one with a path separator; `read_guide` returns JSON either way.
- `tests/test_agent.py`: `test_composition` compares the agent's instructions with the core
  plus the "Guides" section built from the index; `test_the_prompt_says_a_new_service_is_delivered_whole`
  and `test_the_prompt_says_to_point_at_what_is_shared_by_the_id_the_catalog_gives` move to the
  guide and to the `list_instances` description, where those sentences now live;
  the core no longer has the two removed bullets ("delivered whole", "use its azure_id"); the
  core says nothing about who approves and names no team as a deliverer ("platform team" is not
  in the instructions); `read_guide` is among the tools the model sees.
- `tests/test_ecosystem.py`: the contract accepts `adap`, `not-yet`, `never` and refuses
  `outside`; `why` is required exactly when the value is not `adap`; no `why` text in the core
  map contains "team"; the three secret components are `never`.
- `tests/test_guard.py`: the blueprint check as described in 3.
- `make verify` passes.

Real model (`python -m evals.adap_real`, write simulated):

- The harness judges tool calls and the proposal, not prose, and it stays that way: no text
  judge and no banned-phrase list. That no text the agent reads names a team is proved by the
  deterministic tests above; what the agent then says is read by hand in the run outputs and
  quoted in the report.
- `new-api-on-a-platform-that-already-exists`, `api-in-the-gateway-the-platform-shares` and
  `new-service-needs-more-than-one-resource` add `read_guide` to the calls they require. The
  prompt of the last one asks "what does someone else deliver?" today; it becomes "what can you
  not deliver yet?". The shared-gateway fixture keeps its namespace named `platform`: it is a
  namespace listed in `ADAP_SHARED_TEAMS`, not a deliverer.
- A new optional field on a scenario lists calls that must not happen. The cache scenario that
  regressed before uses it for `read_guide`.
- Who runs it: the builder, in this session, with the model credential already saved as a
  network secret and the write simulated, as in the ADR-0009 and ADR-0010 cycles. No new
  credential is asked for.
- The bar: the three scenarios above pass four times out of four each, then one full run passes
  thirteen of thirteen. When a scenario fails, the fix goes in the guide or the tool
  description first; the core changes only when the failing behavior is one every request
  shares. A failure that also happens with the text on `main` is reported as existing
  variation, with both numbers, and does not block. Every run is reported with its count,
  failures included.

## Left to the builder

- Exact wording of the core, of the guide and of the 26 `why` texts, within the rules above.
- The blueprint fields of `new-service` (inputs, steps, checks) in the generator's format.
- Function and test names; how the "Guides" section is formatted, as long as it is one line per
  guide.
- Which sentences of the human-facing docs need rewording.

## What comes after (not designed here)

| Cycle | Adds | Changes in the map |
| --- | --- | --- |
| 2. Repository and pipeline | A guide; the request in the GitOps repository; the automation that runs after the merge | `source-repository`, `ci-pipeline`, `cd-pipeline`, `pipeline-identity` |
| 3. Application in the cluster | A golden path in kro for the workload | `service`, `worker`, `namespace` |
| 4. Follow-up | A read of the pull request, Argo CD and the resource's readiness | none |

Each one gets its own design, in this order.
