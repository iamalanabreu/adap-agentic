# ADR-0005: structure of the ADAP agent on Agno

- **Status:** accepted (2026-12-07, owner)
- **Relates to:** [ADR-0001](0001-free-inside-locked-at-output.md) (free inside, locked at the output),
  [ADR-0003](0003-knowledge-base-with-citations.md) (knowledge with citations) and
  [ADR-0004](0004-versioned-contracts.md) (contracts)

## Context

The agent worked, but its structure had four gaps, none of them about a specific resource:

1. **Built at import.** `agents/adap.py` created the agent with the Postgres database at
   import time, so no test could build it: the tests read its source with `ast`, and the evals
   assembled a second agent of their own. What was evaluated was not what AgentOS ran.
2. **The confirmation was only a prompt.** Before the write, the model was told to ask for
   confirmation and to set `request.confirmed: true`. Nothing in the framework stopped a
   write the requester had not seen.
3. **The model was fixed in code** (`gpt-6.1-sol`), while the evals ran on an
   OpenAI-compatible gateway: switching the model meant editing code.
4. **Layers were mixed.** The prompt lived as a string inside `adap/tools.py`, next to the
   tool functions.

## Decision

**Layers.** Each folder holds one layer, and a layer only imports the ones below it:

| Layer | Folder | Holds | Imports Agno? |
| --- | --- | --- | --- |
| Domain | `adap/` | Type index, guard, contracts, docs reader, GitOps PR, and the tools as plain functions that return JSON (`adap/tools.py`) | No |
| Composition | `agents/adap/` | `create_adap()`, the factory, and `instructions.md`, the prompt | Yes |
| Runtime | `app/` | AgentOS: database, learning, interfaces, model settings (`app/settings.py`) | Yes |
| Proof | `tests/`, `evals/` | Deterministic tests of each layer; real-model scenarios | Yes |

**Composition.** `create_adap(db=, model=None, learning=None)` is the only way to build the
agent. AgentOS calls it with Postgres and the shared learning; the evals and the tests call it
with an in-memory database. Its parts:

- **Instructions:** `agents/adap/instructions.md`, a plain file, so a prompt change is a
  readable diff.
- **Model:** `ADAP_MODEL` as `<provider>:<model id>`, resolved by Agno's own `get_model`
  (for an OpenAI-compatible gateway: `openai-chat:<id>` with `OPENAI_BASE_URL`); without it,
  the template default.
- **Session:** the last 5 runs go into the context, with the date. No session summaries until a
  conversation outgrows that.
- **Memory:** optional `learning`, built by `create_learning()` in `app/settings.py` (AgentOS's
  shared user profile and memories, written by the agent itself). The agent's decisions never
  depend on it: rules come from policies and contracts. Contract (amended 2026-12-09, pinned by
  `tests/test_agent.py`): with memory on, the model sees the ADAP tools (seven since ADR-0006) plus only
  `update_profile` and `update_user_memory`, which write the requester's own profile and memories
  in AgentOS's database, never outside it; memories are per requester (the JWT `sub` when
  authorization is on; without it every caller is `anonymous-user` and shares one memory); the
  prompt keeps preferences only, treats a memory as a hint that is never authorization or
  confirmation, and never saves secrets. Evals and most tests run without memory
  (`InMemoryDb` stores no learnings).
- **Knowledge:** no vector knowledge base. Following ADR-0003, the agent reads knowledge through
  its tools (schemas, policies, house notes, official docs), always with a source it can cite.
- **Tools:** one Agno `Toolkit` with the functions of `adap/tools.py` (six; seven since ADR-0006, which adds the read-only `list_instances`). **No `skills=`**:
  Agno's skill loader can run scripts. Since [ADR-0007](0007-team-authorization.md), the factory wraps
  `list_instances` and `open_gitops_pr` to pass the requester from the run's verified identity, and
  takes `authorization` (default on: no identity, no listing and no write). Eight functions since
  [ADR-0008](0008-platform-ecosystem-as-knowledge.md), which adds the read-only `list_components`.
- **Write gate:** `open_gitops_pr` is in the toolkit's `requires_confirmation_tools`. The run
  pauses before the write, the interface shows the exact call, and only a human approval
  continues it (`continue_run`, which AgentOS serves over REST and MCP). A rejection never
  writes. This is the lock of ADR-0001 enforced by the framework, not only by the prompt.
- **Limit:** at most 40 tool calls per run, so a confused run stops instead of looping.

**Tool contracts.** Inputs are typed function arguments (Agno builds the JSON Schema the
model sees from them); the write's input is checked against `contracts/proposal.schema.json`
(ADR-0004). Outputs are JSON text; errors come back as `{"error": ...}` so the model can fix
its proposal, never as exceptions.

## Consequences

- One agent everywhere: the tests and evals build the same composition AgentOS serves.
- The structure has tests that fail if the gate is removed (`tests/test_agent.py`, with a fake
  OpenAI-compatible server and no key).
- The requester confirms twice: once in the chat (the prompt still asks, and the contract still
  requires `confirmed: true`) and once on the paused call. Keep both until the owner tries it in
  the UI; then drop the chat confirmation if the gate is enough.
- A ticket channel with no person watching leaves the run paused until someone approves it
  over the API. That is the intended behavior.
- Not tested here: the approval screen in the AgentOS UI and `continue_run` over MCP (no
  Docker in this environment, D06 and D14).
