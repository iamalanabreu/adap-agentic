<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="ADAP, an agentic IDP: a request arrives by chat or ticket, the agent reads context with read-only tools, opens a draft GitOps PR, a human approves and Argo CD applies.">
</p>

**ADAP** (Agentic Developer Autonomy Platform) is an agentic IDP. Instead of a portal and
forms, a team asks for what it needs (a cloud resource, an AKS cluster, an API in APIM, a repo
with a pipeline) by chat or ticket. The agent knows the platform's standards and guardrails,
builds the change and opens a draft GitOps PR. A person approves and Argo CD applies.

> [!NOTE]
> **Policy lock, human-approved write (no release tag yet).** The `adap` agent proposes manifests for any Azure Service Operator
> resource (293 types in v2.23.0) or a kro golden path, and only writes after they pass the
> official schema and the platform policies and a person approves the exact call. Each PR states
> where every choice came from (golden path, official docs or assumption). Nothing has been
> applied to a real cloud yet; see the decisions ([ADR-0001](docs/adr/0001-free-inside-locked-at-output.md) to
> [ADR-0011](docs/adr/0011-one-agent-delivers-every-part.md)) and the [debt list](docs/debt.md).

## How it works

The agent is free inside and locked at the output:

1. **Free inside.** An Agno agent, modular by domain, reasons and looks up context, standards
   and current state with read-only tools.
2. **Locked at the output.** The only write is a tool that checks the change against fixed
   rules and opens a draft PR. The agent proposes and never applies.
3. **Human in the middle.** Someone reviews and approves the PR. Argo CD applies it to the
   cluster, with Azure Service Operator (ASO) and kro.

There is no plugin per resource: each resource's schema comes from the official ASO CRDs and
the guardrails are shared CEL rules in `platform/policies/`. Plugins are ADAP's capabilities, a
guide each: optional golden paths (a kro RGD with a guide) for frequent requests and capability
guides for a kind of request that is more than one resource. A service or worker runs in the
cluster through the `workload` golden path: the agent proposes a kro `Workload`, never a raw
Deployment.

## First session

You need `git`, [`uv`](https://docs.astral.sh/uv/), [Claude Code](https://code.claude.com)
and Docker.

```sh
git clone https://github.com/iamalanabreu/adap-agentic.git && cd adap-agentic
git config user.name iamalanabreu
git config user.email 317375711+iamalanabreu@users.noreply.github.com
make setup     # .venv (Python 3.14), dependencies, pre-push gates and the pinned ASO CRDs
make verify    # every offline check CI runs: lint, types, tests, context, gitleaks, identity
make up        # first run creates .env: fill in the model key (never committed), then run it again
```

`make help` lists every target. With AgentOS running: `make health`, `make smoke` (MCP handshake,
no model call), `make logs`, `make down` (keeps the database) and `make reset-db` (deletes it).
Real-model scenarios: export `ADAP_EVAL_API_KEY`, `ADAP_EVAL_BASE_URL` and `ADAP_EVAL_MODEL` in your
shell and run `make evals`. For Claude Code plugins and the code map, also run `./scripts/setup-claude.sh`.

Then open Claude Code in the folder. It starts from [`AGENTS.md`](AGENTS.md), which says where
everything is, which tool to use and how to verify the work.

## What the base includes

| Piece | What for |
| --- | --- |
| `adap` agent ([`agents/adap/`](agents/adap/__init__.py), [`adap/`](adap/README.md)) | Read-only tools and the only write: a draft GitOps PR |
| [`platform/`](platform/README.md) | ASO CRDs pinned by sha256 and CEL policies that apply to everything |
| [`contracts/`](contracts/README.md) | JSON Schemas for the proposal and house standard notes |
| [`plugins/`](plugins/README.md) | ADAP's capabilities, a guide each: golden paths (guide + kro RGD) and capability guides |
| [agentos-docker](https://github.com/agno-agi/agentos-docker) | AgentOS (FastAPI, port 8000) + PostgreSQL in Docker Compose |
| project-context-architect | Scope, boundaries and sources in [`docs/context/adap/`](docs/context/adap/INDEX.md) |
| agent-folder-architect | Generates the folders in `plugins/` from a blueprint |
| superpowers, ponytail, grill-me, karpathy-coder, pw | Claude Code plugins at project scope |
| graphify | Code map for the AI, AST only, no API key |
| projectmem | Project memory across sessions, versioned in `.projectmem/` |
| Context7 and agno-docs | Current documentation over MCP |
| gitleaks + identity gate | Block secrets and wrong emails before the push and again in CI |

## Verify

| Command | What it runs | Needs |
| --- | --- | --- |
| `make lint` | ruff format, ruff check, mypy | nothing |
| `make test` | guard, policies, GitOps PR, docs tool, agent tools, identity gate | nothing (`make crds` once enables the real-schema tests) |
| `make context` | project context against its spec | nothing |
| `make security` | gitleaks and commit identity | nothing |
| `make verify` | all four above | nothing |
| `make up` + `make smoke` | AgentOS and Postgres in Docker, MCP handshake | Docker, model key in `.env` |
| `make evals` | real-LLM scenarios for the `adap` agent | an OpenAI-compatible endpoint and key |

CI runs the same on every PR. `@claude` on a PR or issue calls Claude Code (owner and
collaborators only). Keys live in GitHub Secrets, never in the repository.

## License

[Apache-2.0](LICENSE), inherited from the Agno template. Third-party skills in
`.agents/skills/` keep their own licenses.
