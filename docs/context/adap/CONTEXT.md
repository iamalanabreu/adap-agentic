# ADAP — Agentic Developer Autonomy Platform

Context id: `adap`. Type: `ai`.

## Objective
Build, with Claude Code, the ADAP agent on Agno: an agentic IDP, with no portal and no forms, free inside (read-only tools) and locked at the output (one write tool that checks the official schema and policies and opens a draft GitOps PR).

## Authorized scope
- The repository base: AgentOS template, development skills, Claude Code plugins, MCP, project memory and code map.
- Base security: gitleaks on pre-push and in CI, commit identity gate and secrets only on GitHub.
- ADAP agent core (adap/, agents/adap/): type index from the official ASO CRDs, output guard (schema, CEL policies, path) and the only write (draft GitOps PR), per docs/adr/0001 to 0011.
- Platform rules in platform/ (pinned ASO CRD version and ValidatingAdmissionPolicy policies) and ADAP's capabilities in plugins/, a guide each: golden paths (guide + kro RGD) and capability guides (guide only).
- ADAP's contracts in contracts/ (proposal and house standard JSON Schemas) and house standard notes in knowledge/standards/.
- Read-only inventory of delivered and pending resources, read from the GitOps repository (ADR-0006): the repository is the catalog, with no portal and no separate catalog database.
- Authorization per team (ADR-0007): the requester's teams come from a claim of the verified AgentOS token; the write and the inventory only serve those teams, and each proposal records who asked.
- The platform's ecosystem as knowledge (ADR-0008): a generic, versioned map of the components that exist, how they are named and whether ADAP delivers each one today (knowledge/ecosystem/), read by the list_components tool; no manifest, version or field value in it, and nothing specific to one organization.
- A new service as one delivery (ADR-0009): the agent knows that a repository with a working pipeline is part of it, on GitHub, by a request in the GitOps repository that an automation applies after the merge (ADR-0012).
- Shared platform resources (ADR-0010): every requester may list, read-only, what a team named in ADAP_SHARED_TEAMS marked in the GitOps repository with the adap.io/azure-id annotation, to point their own resources at it; the write stays limited to the requester's teams.
- One agent delivers every part of a request (ADR-0011): no other team takes part of a delivery; the core prompt holds only what applies to every request and each capability has a guide the agent reads on demand with the read-only read_guide tool; the ecosystem map says whether ADAP delivers a component today (adap, not-yet, never), never who else does; who approves a pull request is configured on GitHub.
- Repository requests (ADR-0012, proposed): ADAP's own kind adap.io/v1alpha1 RepositoryRequest, defined by a contract, travels in the same draft pull request under requests/repositories/<team>/; the agent chooses the template with the read-only read_template tool (the organization's template repositories); after the merge a workflow ADAP ships, run in the GitOps repository with a GitHub App token, creates the repository from the template, always private, and gives the team access. It never deletes, renames or changes a repository it did not create.
- The application in the cluster (ADR-0013, proposed): a service or worker is one kro.run/v1alpha1 Workload instance from the workload golden path, in the same draft pull request under workloads/<environment>/<team>/, with the security baseline fixed in the RGD; kro runs in each environment cluster and an ApplicationSet the operator installs once per environment (platform/workloads/) syncs each team's directory into the namespace named after the team; a new version is the same file with a new image. Cluster rules for pod templates and pinned images are written by characteristic and checked against the pinned Kubernetes OpenAPI (platform/kubernetes.lock.json); the agent still never proposes a raw Kubernetes object.
- Follow-up of a request (ADR-0014, proposed): one read-only request_status tool says where a request is, with a stage computed in code, from the pull request and its reviews and the repository automation's commit status (proposal), the hub's Argo CD (delivery) and the live object's own conditions read through Argo CD (readiness); the golden paths carry readyWhen and project their created resources' conditions; it serves only the requester's teams, holds no cluster credential and never writes; the operator sets a read-only Argo CD account and two variables (platform/follow-up/).

## Non-goals
- Applying changes to a cluster or cloud: only Argo CD applies, after human approval.
- Portal, forms, PRD, production deploy and real credentials in the repository.

## Declared technology decisions
- runtime: Agno 3.1.12 / AgentOS (FastAPI, port 8000)
- language: Python 3.14 with uv
- database: PostgreSQL via Docker Compose
- dev_assistant: Claude Code (project-scoped plugins and MCP)
- target_platform: GitHub, Azure Service Operator, kro, Argo CD

## Constraints
- Everything installed at project level, versioned in the repo and referenced in AGENTS.md; nothing depends on the opener's machine or account.
- The project-context-architect and agent-folder-architect skills are mandatory.
- One responsibility per folder; .agents/skills/ is the single place for development skills.
- Secrets never enter git; example.env only lists names.
- Public repo: no internal product, team, person, host, IP, tenant, subscription or repository, not even in examples.
- Every commit with author and committer iamalanabreu <317375711+iamalanabreu@users.noreply.github.com>.
- The agent proposes, a human approves and Argo CD applies; the agent never applies.
- Target platform: GitHub, Azure Service Operator (ASO) and kro, applied through GitOps; capabilities come in as plugins, one folder per plugin.
- English everywhere: code, tool names, docs, commits and PRs; the agent answers each requester in their language.

## Sources and confidence
- Template agentos-docker (commit 0f29d2c): https://github.com/agno-agi/agentos-docker [inspected]
- Template documentation: https://docs.agno.com/deploy/templates/docker/deploy [supplied]
- Skills in Agno: https://docs.agno.com/skills/overview [supplied]
- Project-scoped plugins: https://code.claude.com/docs/en/plugins/install [supplied]
- graphify: https://pypi.org/project/graphifyy/ [inspected]
- projectmem: https://github.com/riponcm/projectmem [inspected]
- claude-skills marketplace: https://github.com/alirezarezvani/claude-skills [inspected]
- Azure Service Operator v2.23.0 CRDs: https://github.com/Azure/azure-service-operator/releases/tag/v2.23.0 [inspected]

## Acceptance contract
- pytest -q tests passes without a model key, covering the type index, locked output and agent tools.
- A manifest outside the official schema, with an unknown field or violating a policy never reaches the GitHub API; every opened PR is a draft.
- The adap agent has only read tools, open_gitops_pr (paused for human approval) and the requester's own memory tools, and none that runs a script.
- gitleaks blocks a push with a fake secret and the gate blocks a commit with another email.
- A new session, with only AGENTS.md, finds the context, ADRs, plans, debt, plugins and AgentOS.
- list_instances only reads; without GITOPS_REPO or GITOPS_TOKEN it returns an empty, simulated inventory and makes no HTTP call.
- With a verified identity, open_gitops_pr refuses a team outside the requester's teams before any HTTP call and list_instances only shows their teams; with authorization on and no verified identity, both refuse.
- Every component the ecosystem map says ADAP delivers is made of types in the pinned ASO CRDs, in a golden path or among ADAP's own kinds (contracts with x-adap-kind); a map that breaks its contract is refused, and a choice that cites a component not in the map never reaches the GitHub API.
- A repository request whose file path does not match its content, whose template or team does not exist, or whose name belongs to a repository ADAP did not create, fails the automation's run before anything is written.
- A Workload whose team differs from its namespace, whose environment differs from the proposal's or is not a DNS label, or whose image is unpinned or :latest never reaches the GitHub API; every Workload template, filled, validates against the pinned Kubernetes schema and the baseline rules.
- request_status refuses another team before any HTTP call and never returns a resource's spec.

## Execution state
This context package is documentation, not a deployed application. No build, provider,
cloud permission, integration or acceptance test is implied by its creation.
