# Graph Report - adap-agentic  (2026-12-14)

## Corpus Check
- 257 files · ~129,820 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 12 file(s) not represented in the graph (top: (none) 9, .toml 1, .jsonl 1)

## Summary
- 2669 nodes · 4297 edges · 203 communities (175 shown, 28 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 206 edges (avg confidence: 0.93)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c9ae80c3`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read_template
- aws.py
- render_motion_gif.py
- agentos-api
- agent-folder-architect/scripts/safe_files.py
- New service
- test_templates.py
- steps
- test_commit_identity.py
- main.py
- manifest
- templates.py
- settings.py
- environment
- httpx
- interface
- interface
- interface
- resourceRules
- default_model
- mcp_check.sh
- test_guard.py
- entrypoint.sh
- format.sh
- generate_requirements.sh
- ci.yml
- venv_setup.sh
- setup-claude.sh
- pr-lint.yml
- body
- with
- hooks
- body
- updates
- gitleaks
- tools.py
- on
- commit-identity
- spec
- scan-secrets.sh
- AGENTS.md
- resourceRules
- resourceRules
- agno-template-readme.md
- AgentOS: The self-driving agent platform
- resourceRules
- get_postgres_db
- Workflow
- resourceRules
- ADAP — Agentic Developer Autonomy Platform
- AKS cluster
- API Management service
- Storage Account
- Application in the cluster: ADAP delivers a service's workload as a kro golden path
- Workload
- storage-account/assets/platform/rgd.yaml
- create_learning
- Writing README SVGs
- project-context-architect/SKILL.md
- domain-api/.github/workflows/cd.yaml
- Project-native hero
- adap_real.py
- sandbox.py
- projectmem AI Instructions
- aks-cluster/SKILL.md
- private-storage.yaml
- resourceRules
- spec
- spec
- worker/.github/workflows/cd.yaml
- spec
- _json
- Extend an Agent
- test_agent.py
- domain-api/.github/workflows/ci.yaml
- Fluxo obrigatorio
- test_agent_tools.py
- GitHub-safe README motion
- Theme-specific visual direction
- Create Evals
- Improve
- projectmem - adap-agentic
- beautify-github-readme/SKILL.md
- GitHub README canvas
- Optional showcase contribution
- apim-service/SKILL.md
- storage-account/SKILL.md
- Repository and pipeline: ADAP delivers the repository a service starts from
- Plan: ADAP core on Agno (v0.1.0)
- 0004-prompt-line-ask-once-for-its-azure-resource-id-m.md
- schemas.py
- propose
- test_contracts.py
- worker/.github/workflows/ci.yaml
- README content architecture
- Hybrid SVG composition
- workload/SKILL.md
- registry.py
- env
- scaffold.py
- concurrency
- ADAP: entry point for coding agents
- spec
- Deploy the Platform
- Project Map - adap-agentic
- Guia de adaptacao por contexto
- Scaling guidance
- pull_request_template.md
- template
- schema
- 0006-after-read-guide-3-of-16-first-answers-to-englis.md
- resourceRules
- docs/README.md
- template
- tests/README.md
- resourceRules
- resourceRules
- resourceRules
- spec
- spec
- PrivateEndpointsPrivateDnsZoneGroup financedata-blob-dns
- tags
- ADR-0006: the GitOps repository is the catalog
- domain-api
- 0007-a-private-storage-request-account-private-endpoi.md
- 0008-guide-said-list-instances-by-team-shows-what-is.md
- armId
- ADR-0001: agent free inside, locked at the output
- resourceRules
- Design: one agent, a short core and a guide per capability
- spec
- components
- Tasks (vertical slices)
- ADR-0007: the requester's teams come from the verified identity
- Runbook: ADAP end to end
- 0003-list-instances-team-filter-never-reached-the-mod.md
- components
- 0001-e2e-duplicate-not-detected-model-called-list-ins.md
- components
- components
- components
- 0002-real-model-evals-gateway-model-redis-without-gol.md
- components
- components
- components
- template
- components
- components
- conventions.yaml
- agent-folder-architect/SKILL.md
- schema
- ADR-0008: the platform ecosystem is knowledge the agent starts with
- 0005-eval-id-made-of-zeros-came-back-from-the-model-a.md
- test_inventory.py
- read_docs
- aks-cluster/assets/platform/rgd.yaml
- ADR-0009: a new service is delivered whole, repository and pipeline included
- apim-service/assets/platform/rgd.yaml
- worker
- tags
- with
- labels
- read_guide
- Portas de qualidade para pasta operacional
- Pendências e suposições declaradas
- tags
- Pendências e suposições declaradas
- Pendências e suposições declaradas
- describe_kind
- file_content
- test_ecosystem.py
- architect.py
- test_repositories_automation.py
- list_components
- kro-clusterrole.yaml
- Create a New Agent
- context.py
- hashlib
- adap-agentic — plan
- instructions
- Contrato de blueprint — versão 1.0
- list_kinds
- ADR-0011: one agent delivers every part, with a short core and a guide per capability
- validate_manifests
- spec
- Set Up the Platform
- yaml
- platform/README.md
- test_the_agent_names_no_team_and_no_approver
- ADR-0010: what a platform team shares is readable by every requester, with its Azure id
- resources
- Hermes adapter and operational contract
- test_guides.py
- ADR-0004: versioned contracts for what crosses ADAP's boundaries
- Pendências e suposições declaradas
- INDEX.md
- platform/workloads/

## God Nodes (most connected - your core abstractions)
1. `propose()` - 43 edges
2. `check()` - 34 edges
3. `GuardError` - 31 edges
4. `describe_kind()` - 25 edges
5. `create_adap()` - 23 edges
6. `read()` - 22 edges
7. `req()` - 21 edges
8. `SandboxDeployment` - 19 edges
9. `file_content()` - 19 edges
10. `index()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Folder map (one responsibility per folder)` --references--> `create_adap()`  [INFERRED]
  AGENTS.md → agents/adap/__init__.py
- `Structure` --references--> `create_adap()`  [INFERRED]
  .projectmem/PROJECT_MAP.md → agents/adap/__init__.py
- `6. Repository requests (ADR-0012)` --references--> `read_template()`  [INFERRED]
  docs/e2e.md → adap/tools.py
- `Evidence (2026-12-11)` --references--> `read_template()`  [INFERRED]
  docs/e2e.md → adap/tools.py
- `Task 2: The proposal and the pull request for a repository` --references--> `_has_standard()`  [INFERRED]
  docs/superpowers/plans/2026-12-13-repository-and-pipeline.md → adap/gitops.py

## Import Cycles
- None detected.

## Communities (203 total, 28 thin omitted)

### Community 0 - "read_template"
Cohesion: 0.15
Nodes (14): read_template(), Debt, Checkpoints, Close cycle 2: the deferred review minors of PR #21, Context, Dependency graph, Global Constraints, Rulings in this plan (for the owner) (+6 more)

### Community 1 - "aws.py"
Cohesion: 0.06
Nodes (26): 1. Configure AWS, 2. Create the resources, 3. Create credentials for your API, 4. Connect and deploy, 5. Try a coding agent, Add agents for more repositories, AWS AgentCore sandbox, Enable a coding agent (+18 more)

### Community 2 - "render_motion_gif.py"
Cohesion: 0.11
Nodes (28): audit_svg(), local_target(), main(), build_frames(), choose_renderer(), command_path(), ease_out_cubic(), encode_gif() (+20 more)

### Community 3 - "agentos-api"
Cohesion: 0.04
Nodes (44): build, command, container_name, depends_on, env_file, environment, extra_hosts, image (+36 more)

### Community 4 - "agent-folder-architect/scripts/safe_files.py"
Cohesion: 0.08
Nodes (42): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+34 more)

### Community 5 - "New service"
Cohesion: 0.07
Nodes (24): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas, Critérios objetivos de validacao (+16 more)

### Community 6 - "test_templates.py"
Cohesion: 0.23
Nodes (9): TemplateError, github(), test_a_full_listing_without_more_pages_does_not_warn(), test_a_name_missing_from_a_partial_listing_says_the_listing_was_partial(), test_a_name_that_is_not_a_template_is_refused_without_reading_it(), test_an_empty_prefix_means_the_default(), test_it_lists_only_template_repositories_with_the_prefix(), test_more_than_300_files_are_cut_with_a_warning() (+1 more)

### Community 7 - "steps"
Cohesion: 0.05
Nodes (42): concurrency, if, permissions, runs-on, steps, timeout-minutes, cancel-in-progress, group (+34 more)

### Community 8 - "test_commit_identity.py"
Cohesion: 0.12
Nodes (23): adap-agentic repository base: implementation plan, Global Constraints, Review Focus, Task 1: Template and identity, Task 2: Mandatory skills and beautify-github-readme, Task 3: Project context, Task 4: Plugins, MCP, graphify and projectmem, Task 5: Security and CI (+15 more)

### Community 9 - "main.py"
Cohesion: 0.18
Nodes (3): attach_interfaces(), mcp_auth(), AgentOS

### Community 10 - "manifest"
Cohesion: 0.12
Nodes (16): description, quick_prompts, description, quick_prompts, description, quick_prompts, description, quick_prompts (+8 more)

### Community 11 - "templates.py"
Cohesion: 0.24
Nodes (10): _client(), _config(), _cut(), listing(), _org_templates(), read(), _simulated(), _summary() (+2 more)

### Community 13 - "environment"
Cohesion: 0.15
Nodes (12): command, environment, volumes, ports, AGENTOS_URL, AGNO_DEBUG, MCP_CONNECT_SECRET, RUNTIME_ENV (+4 more)

### Community 14 - "httpx"
Cohesion: 0.11
Nodes (13): allowed(), _cache_dir(), DocsError, _excerpt(), read(), search(), _text(), cache() (+5 more)

### Community 15 - "interface"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 16 - "interface"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 17 - "interface"
Cohesion: 0.40
Nodes (4): interface, default_prompt, display_name, short_description

### Community 18 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 19 - "default_model"
Cohesion: 0.20
Nodes (5): agents/, 1. Find the agent worth building, default_model(), manager_model(), main()

### Community 21 - "test_guard.py"
Cohesion: 0.11
Nodes (28): check(), test_a_query_gives_each_kind_in_its_newest_stable_version(), deployment(), kinds(), storage(), test_a_container_below_the_workload_baseline_is_denied(), test_a_deployment_with_the_workload_baseline_passes_the_cluster_rules(), test_a_golden_path_instance_must_belong_to_its_namespace() (+20 more)

### Community 25 - "ci.yml"
Cohesion: 0.18
Nodes (8): jobs, validate, name, name, runs-on, timeout-minutes, check-commit-identity.sh script, validate.sh script

### Community 31 - "pr-lint.yml"
Cohesion: 0.11
Nodes (18): concurrency, cancel-in-progress, group, TITLE, jobs, title, name, on (+10 more)

### Community 32 - "body"
Cohesion: 0.15
Nodes (12): description, label, placeholder, body, attributes, id, type, validations (+4 more)

### Community 33 - "with"
Cohesion: 0.21
Nodes (13): steps, steps, name, run, uses, with, working-directory, steps (+5 more)

### Community 34 - "hooks"
Cohesion: 0.15
Nodes (12): default_install_hook_types, always_run, entry, id, language, name, pass_filenames, stages (+4 more)

### Community 35 - "body"
Cohesion: 0.17
Nodes (11): description, label, body, attributes, id, type, validations, description (+3 more)

### Community 36 - "updates"
Cohesion: 0.20
Nodes (9): patterns, github-actions, interval, updates, directory, groups, package-ecosystem, schedule (+1 more)

### Community 37 - "gitleaks"
Cohesion: 0.25
Nodes (8): name, permissions, runs-on, timeout-minutes, gitleaks, permissions, contents, pull-requests

### Community 38 - "tools.py"
Cohesion: 0.10
Nodes (9): check_team(), Requester, _annotations(), _check(), _git(), _has_standard(), _push_git(), open_gitops_pr() (+1 more)

### Community 39 - "on"
Cohesion: 0.40
Nodes (5): on, pull_request, push, branches, branches

### Community 40 - "commit-identity"
Cohesion: 0.50
Nodes (4): name, runs-on, timeout-minutes, commit-identity

### Community 41 - "spec"
Cohesion: 0.05
Nodes (43): apiVersion, kind, metadata, spec, apiVersion, kind, metadata, spec (+35 more)

### Community 43 - "AGENTS.md"
Cohesion: 0.24
Nodes (6): adap/, First session, How it works, License, Verify, What the base includes

### Community 44 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 45 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 46 - "agno-template-readme.md"
Cohesion: 0.19
Nodes (6): app/, evals/, uv, agno-docs, context7, projectmem

### Community 47 - "AgentOS: The self-driving agent platform"
Cohesion: 0.10
Nodes (21): 1. Configure the host, 1. Start the platform, 2. Connect the UI, 2. Set up authentication, 3. Build your first agent, 3. Start the production services, AgentOS: The self-driving agent platform, Build and improve your agents (+13 more)

### Community 48 - "resourceRules"
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

### Community 49 - "get_postgres_db"
Cohesion: 0.11
Nodes (16): 1. Establish the scope, 2. Compare declarations, documentation and behavior, 3. Verify proportionately, 4. Report, Review and Improve, get_postgres_db(), db/, AgentOS your own Docker host template (+8 more)

### Community 50 - "Workflow"
Cohesion: 0.12
Nodes (16): 10. Hand off safely, 1. Confirm the mode before editing, 2. Inspect before designing, 3. Confirm the visual implementation before creating hero-like assets, 4. Extract the project story, 5. Define a theme-specific visual system, 6. Execute only the selected mode, 7. Build the visual layer (+8 more)

### Community 51 - "resourceRules"
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

### Community 52 - "ADAP — Agentic Developer Autonomy Platform"
Cohesion: 0.22
Nodes (9): Acceptance contract, ADAP — Agentic Developer Autonomy Platform, Authorized scope, Constraints, Declared technology decisions, Execution state, Non-goals, Objective (+1 more)

### Community 53 - "AKS cluster"
Cohesion: 0.13
Nodes (15): Acionamento, AKS cluster, Ações sujeitas a aprovação, Contexto e fonte de verdade, Decisões condicionais, Entradas e validação inicial, Entregáveis e aceite, Limites operacionais (+7 more)

### Community 54 - "API Management service"
Cohesion: 0.13
Nodes (15): Acionamento, API Management service, Ações sujeitas a aprovação, Contexto e fonte de verdade, Decisões condicionais, Entradas e validação inicial, Entregáveis e aceite, Limites operacionais (+7 more)

### Community 55 - "Storage Account"
Cohesion: 0.13
Nodes (15): Acionamento, Ações sujeitas a aprovação, Contexto e fonte de verdade, Decisões condicionais, Entradas e validação inicial, Entregáveis e aceite, Limites operacionais, Portable resource manifest (+7 more)

### Community 56 - "Application in the cluster: ADAP delivers a service's workload as a kro golden path"
Cohesion: 0.08
Nodes (26): allowed_group(), ADR-0013: a service's workload is a kro golden path, expanded in its environment's cluster, Alternatives, Consequences, Context, Decision, Task 1: ADAP's own kind in the type index and the guard, Checkpoints (+18 more)

### Community 57 - "Workload"
Cohesion: 0.13
Nodes (15): Acionamento, Ações sujeitas a aprovação, Contexto e fonte de verdade, Decisões condicionais, Entradas e validação inicial, Entregáveis e aceite, Limites operacionais, Portable resource manifest (+7 more)

### Community 58 - "storage-account/assets/platform/rgd.yaml"
Cohesion: 0.15
Nodes (13): adap.io/public-network-exception, apiVersion, kind, metadata, annotations, name, id, template (+5 more)

### Community 59 - "create_learning"
Cohesion: 0.14
Nodes (7): create_adap(), create_learning(), ADR-0005: structure of the ADAP agent on Agno, Consequences, Context, Decision, test_with_memory_on_the_model_sees_only_the_adap_tools_and_the_memory_tools()

### Community 60 - "Writing README SVGs"
Cohesion: 0.15
Nodes (13): Build in this order, Choose hand-authored SVG or a layout engine deliberately, Decide between SVG and raster, Design for the rendered width, Draw project material, not tech decoration, Embed in README, Handle typography deliberately, Make compact attribution feel native (+5 more)

### Community 61 - "project-context-architect/SKILL.md"
Cohesion: 0.15
Nodes (9): Project Context Architect, Safe adoption, Project context input, Acceptance, Decision contract, Project Context Architect, Resources, Terminal commands (+1 more)

### Community 62 - "domain-api/.github/workflows/cd.yaml"
Cohesion: 0.11
Nodes (18): jobs, publish, name, on, push, permissions, contents, id-token (+10 more)

### Community 63 - "Project-native hero"
Cohesion: 0.17
Nodes (11): Choose a composition mode, Choose how identity and proof meet, Choose typography from the project, Combine title and demonstration, Example translations, One-board hero, Project-native hero, Start from five facts (+3 more)

### Community 64 - "adap_real.py"
Cohesion: 0.14
Nodes (10): Task 6: The guide, the map, the core sentence and the scenarios, as_requester(), catalog_answer(), docs_answer(), main(), model(), play(), run_scenario() (+2 more)

### Community 65 - "sandbox.py"
Cohesion: 0.12
Nodes (6): create_claude_engineer(), create_codex_engineer(), agentcore_sandbox(), docker_sandbox(), sandbox_env(), sandbox_provider()

### Community 66 - "projectmem AI Instructions"
Cohesion: 0.17
Nodes (11): Auto-Capture (active), Execution Rules, MANDATORY Triggers — You MUST act on these automatically, Minimal prompt for AI tools (Universal Mode), Pre-commit safety net, projectmem AI Instructions, Rules summary, Start of every session (+3 more)

### Community 67 - "aks-cluster/SKILL.md"
Cohesion: 0.24
Nodes (6): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Critérios objetivos de validacao, Protocolo de execução

### Community 68 - "private-storage.yaml"
Cohesion: 0.14
Nodes (19): ResourceGroup finance-hml, StorageAccount financedata, PrivateDnsZone privatelink-blob, PrivateDnsZonesVirtualNetworkLink privatelink-blob-vnet-hml, name, namespace, apiVersion, kind (+11 more)

### Community 69 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 70 - "spec"
Cohesion: 0.12
Nodes (16): name, name, accessTier, allowBlobPublicAccess, allowSharedKeyAccess, kind, minimumTlsVersion, owner (+8 more)

### Community 71 - "spec"
Cohesion: 0.14
Nodes (14): enableAzureRBAC, managed, type, enabled, name, aadProfile, agentPoolProfiles, disableLocalAccounts (+6 more)

### Community 72 - "worker/.github/workflows/cd.yaml"
Cohesion: 0.11
Nodes (18): jobs, publish, name, on, push, permissions, contents, id-token (+10 more)

### Community 73 - "spec"
Cohesion: 0.18
Nodes (13): name, spec, capacity, name, environment, location, owner, publicNetworkAccess (+5 more)

### Community 74 - "_json"
Cohesion: 0.29
Nodes (4): _json(), list_instances(), _trim(), test_inventory_errors_come_back_as_text()

### Community 75 - "Extend an Agent"
Cohesion: 0.20
Nodes (10): 0. Select the development runtime, 1. Read the agent, 2. Resolve the requested change, 3. Ground the change, 4. Propose, then edit, 5. Reload the selected runtime, 6. Smoke test, 7. Loop or wrap up (+2 more)

### Community 76 - "test_agent.py"
Cohesion: 0.09
Nodes (16): as_requester(), confirmed_write(), fake_model(), answer(), listed(), system_prompt(), test_confirmed_write_simulates_without_gitops_credentials(), test_list_instances_says_to_point_at_what_is_shared_by_its_azure_id() (+8 more)

### Community 77 - "domain-api/.github/workflows/ci.yaml"
Cohesion: 0.17
Nodes (11): runs-on, steps, jobs, build, name, on, pull_request, permissions (+3 more)

### Community 78 - "Fluxo obrigatorio"
Cohesion: 0.15
Nodes (12): 1. Entender a capacidade e o local, 2. Entrevista orientada a lacunas, 3. Projetar estrutura minima + extensoes contextualizadas, 4. Gerar blueprint rastreavel, 5. Criar sem destruir, 6. Provar o funcionamento, 7. Congelar o que foi aprovado, 8. Evoluir sem acumular lixo (+4 more)

### Community 79 - "test_agent_tools.py"
Cohesion: 0.33
Nodes (4): _requester(), _tools(), list_instances(), open_gitops_pr()

### Community 80 - "GitHub-safe README motion"
Cohesion: 0.25
Nodes (8): Confirm the output, GitHub-safe README motion, Keep flat animation compact, Make motion feel comfortable, Motion defaults, Prepare the SVG and motion spec, Render the GIF, Verify before embedding

### Community 81 - "Theme-specific visual direction"
Cohesion: 0.25
Nodes (7): Composition patterns, Derivation order, Monochrome technical direction, Restraint rules, Theme cues, Theme-specific visual direction, Visual grammar

### Community 82 - "Create Evals"
Cohesion: 0.25
Nodes (8): 1. Pick the agent, 2. Map what it promises, 3. Mine the platform, 4. Propose what to test, 5. Write the case, 6. Run and audit, 7. Hand over, Create Evals

### Community 83 - "Improve"
Cohesion: 0.25
Nodes (8): Diagnose from evidence, Establish the target and execution context, Find weaknesses with simulations, Improve, Make and verify targeted improvements, Read production sessions and traces, Retain useful evals and report, Select the evidence source first

### Community 84 - "projectmem - adap-agentic"
Cohesion: 0.25
Nodes (7): Decisions, Key files, Notes, Open questions, Project purpose, projectmem - adap-agentic, Recent issues

### Community 86 - "GitHub README canvas"
Cohesion: 0.29
Nodes (7): Accessibility and trust, Asset strategy, Avoid fragile SVG features, GitHub README canvas, Reliable building blocks, Responsive behavior, SVG defaults

### Community 87 - "Optional showcase contribution"
Cohesion: 0.29
Nodes (6): Ask once, without pressure, Eligibility gate, Optional showcase contribution, Prepare the proposal, Publish only with explicit approval, Target file and asset rules (strict)

### Community 88 - "apim-service/SKILL.md"
Cohesion: 0.24
Nodes (6): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Critérios objetivos de validacao, Protocolo de execução

### Community 89 - "storage-account/SKILL.md"
Cohesion: 0.24
Nodes (6): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Critérios objetivos de validacao, Protocolo de execução

### Community 90 - "Repository and pipeline: ADAP delivers the repository a service starts from"
Cohesion: 0.20
Nodes (9): Anti-goals (a failure even if it works), Approaches considered, Calls I made (for the owner to check), Decisions taken with the owner (2026-12-13), Goals, Intent, Non-goals, Repository and pipeline: ADAP delivers the repository a service starts from (+1 more)

### Community 91 - "Plan: ADAP core on Agno (v0.1.0)"
Cohesion: 0.29
Nodes (7): Phase 0: decision and context, Phase 1: requests as data (`adap/catalog.py`), Phase 2: locked output (`adap/gitops.py`), Phase 3: agent (`adap/tools.py`, `agents/adap.py`, `app/main.py`), Phase 4: initial plugins (agent-folder-architect, hermes layout), Phase 5: wrap-up, Plan: ADAP core on Agno (v0.1.0)

### Community 93 - "schemas.py"
Cohesion: 0.10
Nodes (23): bindings(), bundle_path(), _cache_dir(), fetch(), index(), _inline(), Kind, kubernetes_dir() (+15 more)

### Community 94 - "propose"
Cohesion: 0.15
Nodes (33): propose(), call(), GuardError, test_house_standard_choice_needs_a_note(), aks(), bare_remote(), _git(), github_fake() (+25 more)

### Community 95 - "test_contracts.py"
Cohesion: 0.12
Nodes (13): errors(), standard(), standard_path(), _validator(), standards(), test_a_choice_may_cite_a_platform_ecosystem_component(), test_a_choice_may_cite_a_platform_policy_by_name(), test_broken_note_is_never_half_read() (+5 more)

### Community 96 - "worker/.github/workflows/ci.yaml"
Cohesion: 0.17
Nodes (11): runs-on, steps, jobs, build, name, on, pull_request, permissions (+3 more)

### Community 97 - "README content architecture"
Cohesion: 0.33
Nodes (5): Editing rules, Plain-language sequence, README content architecture, The first-screen test, Visual-to-text division

### Community 98 - "Hybrid SVG composition"
Cohesion: 0.33
Nodes (6): Chroma-key subject brief, Composition rules, Hybrid SVG composition, Output contract, Production sequence, Validation

### Community 99 - "workload/SKILL.md"
Cohesion: 0.19
Nodes (8): apiVersion, kind, Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Critérios objetivos de validacao, Protocolo de execução

### Community 100 - "registry.py"
Cohesion: 0.09
Nodes (3): create_knowledge(), build_db_url(), Decision

### Community 101 - "env"
Cohesion: 0.33
Nodes (6): GITHUB_TOKEN, PR_BASE, PR_HEAD, PUSH_BEFORE, PUSH_SHA, env

### Community 102 - "scaffold.py"
Cohesion: 0.41
Nodes (8): BlueprintError, get_objects(), get_strings(), safe_inline(), safe_path(), scan_secrets(), text_value(), validate_blueprint()

### Community 103 - "concurrency"
Cohesion: 0.67
Nodes (3): concurrency, cancel-in-progress, group

### Community 104 - "ADAP: entry point for coding agents"
Cohesion: 0.22
Nodes (9): ADAP: entry point for coding agents, First use in a fresh clone, Folder map (one responsibility per folder), graphify, How to extend what ADAP serves, How to verify, projectmem, Rules (+1 more)

### Community 105 - "spec"
Cohesion: 0.25
Nodes (8): apiVersion, kind, spec, environment, location, redundancy, schema, team

### Community 106 - "Deploy the Platform"
Cohesion: 0.40
Nodes (5): 1. Prepare, 2. Choose first deployment or update, 3. Complete authentication and settings, 4. Verify and hand over, Deploy the Platform

### Community 107 - "Project Map - adap-agentic"
Cohesion: 0.29
Nodes (6): Project Map - adap-agentic, Project purpose, Relationships, Stack, Structure, Suggested first reads

### Community 108 - "Guia de adaptacao por contexto"
Cohesion: 0.33
Nodes (5): Classificar antes de escolher arquivos, Fontes de verdade e conflitos, Guia de adaptacao por contexto, Matriz para selecionar arquivos, Permissoes e dados

### Community 109 - "Scaling guidance"
Cohesion: 0.50
Nodes (4): Initial deployment, Optional multi-replica architecture, Scaling guidance, Verify before increasing replicas

### Community 110 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Checklist, Summary, Type of change

### Community 111 - "template"
Cohesion: 0.33
Nodes (6): adap.io/public-network-exception, annotations, template, apiVersion, kind, metadata

### Community 112 - "schema"
Cohesion: 0.33
Nodes (6): id, apiVersion, kind, spec, resources, schema

### Community 114 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 116 - "template"
Cohesion: 0.18
Nodes (11): template, app.kubernetes.io/name, matchLabels, ports, replicas, selector, apiVersion, automountServiceAccountToken (+3 more)

### Community 120 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 121 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 122 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 123 - "spec"
Cohesion: 0.14
Nodes (14): bypass, defaultAction, name, allowBlobPublicAccess, allowCrossTenantReplication, allowSharedKeyAccess, defaultToOAuthAuthentication, kind (+6 more)

### Community 124 - "spec"
Cohesion: 0.18
Nodes (11): PrivateEndpoint pe-financedata-blob, apiVersion, kind, spec, groupIds, name, privateLinkServiceReference, group (+3 more)

### Community 125 - "PrivateEndpointsPrivateDnsZoneGroup financedata-blob-dns"
Cohesion: 0.18
Nodes (11): PrivateEndpointsPrivateDnsZoneGroup financedata-blob-dns, name, privateDnsZoneReference, group, kind, name, apiVersion, kind (+3 more)

### Community 126 - "tags"
Cohesion: 0.24
Nodes (11): name, spec, spec, spec, azureName, location, owner, registrationEnabled (+3 more)

### Community 127 - "ADR-0006: the GitOps repository is the catalog"
Cohesion: 0.50
Nodes (4): ADR-0006: the GitOps repository is the catalog, Consequences, Context, Decision

### Community 128 - "domain-api"
Cohesion: 0.50
Nodes (3): domain-api, What a new repository gets, What the team fills in

### Community 131 - "armId"
Cohesion: 0.40
Nodes (5): armId, subnet, virtualNetwork, reference, reference

### Community 132 - "ADR-0001: agent free inside, locked at the output"
Cohesion: 0.40
Nodes (5): ADR-0001: agent free inside, locked at the output, Consequences, Context, Decision, Rejected alternatives

### Community 133 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 134 - "Design: one agent, a short core and a guide per capability"
Cohesion: 0.20
Nodes (9): Anti-goals, Approaches, Constraints, Design: one agent, a short core and a guide per capability, Goals, Intent and why, Left to the builder, Non-goals (+1 more)

### Community 135 - "spec"
Cohesion: 0.33
Nodes (6): spec, environment, location, nodeCount, team, vmSize

### Community 136 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 138 - "Tasks (vertical slices)"
Cohesion: 0.20
Nodes (8): - [ ] S1: Same template prefix on both sides, - [ ] S3: `read_template` says when its answer is partial, - [ ] S4: Topics are a claim, provenance decides, - [ ] S6: Records, Tasks (vertical slices), handler(), test_a_template_without_readme_warns(), test_more_than_1000_repositories_warns()

### Community 139 - "ADR-0007: the requester's teams come from the verified identity"
Cohesion: 0.50
Nodes (4): ADR-0007: the requester's teams come from the verified identity, Consequences, Context, Decision

### Community 140 - "Runbook: ADAP end to end"
Cohesion: 0.20
Nodes (10): 1. AgentOS with Postgres, 3. Authorization per team (ADR-0007), 4. Real-model evals, 5. Cluster: policies and golden paths, 6. Repository requests (ADR-0012), Evidence (2026-12-11), Limits found, Prerequisites (+2 more)

### Community 142 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 144 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 145 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 146 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 148 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 149 - "components"
Cohesion: 0.15
Nodes (12): components, delivery, id, kinds, name, needs, per, what (+4 more)

### Community 150 - "components"
Cohesion: 0.15
Nodes (12): components, delivery, id, kinds, name, needs, per, what (+4 more)

### Community 151 - "template"
Cohesion: 0.33
Nodes (6): adap.io/public-network-exception, annotations, template, apiVersion, kind, metadata

### Community 152 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 153 - "components"
Cohesion: 0.14
Nodes (13): components, delivery, id, kinds, name, needs, per, what (+5 more)

### Community 154 - "conventions.yaml"
Cohesion: 0.25
Nodes (7): environments, naming, notes, pattern, regions, brazilsouth, eastus2

### Community 155 - "agent-folder-architect/SKILL.md"
Cohesion: 0.13
Nodes (11): Contexto da solicitação, Procedimento obrigatório, Prompt mestre — Criar uma pasta operacional inteligente, Regras de qualidade, Agent Folder Architect, Agent Folder Architect, Commands through the terminal tool, Persistent routing contract (+3 more)

### Community 156 - "schema"
Cohesion: 0.33
Nodes (6): id, apiVersion, kind, spec, resources, schema

### Community 157 - "ADR-0008: the platform ecosystem is knowledge the agent starts with"
Cohesion: 0.40
Nodes (5): ADR-0008: the platform ecosystem is knowledge the agent starts with, Alternatives, Consequences, Context, Decision

### Community 159 - "test_inventory.py"
Cohesion: 0.05
Nodes (37): _azure_id(), _instance(), instances(), _matches(), shared_teams(), _wanted(), Review Focus, Task 0: Branch, plan and spec status (+29 more)

### Community 160 - "read_docs"
Cohesion: 0.25
Nodes (8): read_docs(), ADR-0003: knowledge base with citations, Alternatives, Consequences, Context, First delivery, Implementation (v0.2.0), Premise: demand is random

### Community 161 - "aks-cluster/assets/platform/rgd.yaml"
Cohesion: 0.40
Nodes (4): apiVersion, kind, metadata, name

### Community 162 - "ADR-0009: a new service is delivered whole, repository and pipeline included"
Cohesion: 0.40
Nodes (5): ADR-0009: a new service is delivered whole, repository and pipeline included, Alternatives, Consequences, Context, Decision

### Community 163 - "apim-service/assets/platform/rgd.yaml"
Cohesion: 0.40
Nodes (4): apiVersion, kind, metadata, name

### Community 164 - "worker"
Cohesion: 0.50
Nodes (3): What a new repository gets, What the team fills in, worker

### Community 165 - "tags"
Cohesion: 0.50
Nodes (4): tags, environment, managed-by, team

### Community 166 - "with"
Cohesion: 0.05
Nodes (37): concurrency, cancel-in-progress, group, environment, runs-on, steps, ADAP_REF, ADAP_TEAM_PREFIX (+29 more)

### Community 167 - "labels"
Cohesion: 0.22
Nodes (9): app.kubernetes.io/name, environment, managed-by, team, metadata, labels, name, template (+1 more)

### Community 168 - "read_guide"
Cohesion: 0.17
Nodes (14): read_guide(), Global Constraints, Not verified by this plan, One agent, short core and capability guides: implementation plan, Review Focus, Task 0: Branch and plan, Task 2: Reading a guide, Task 3: The first guide, `new-service` (+6 more)

### Community 169 - "Portas de qualidade para pasta operacional"
Cohesion: 0.25
Nodes (7): Diagnostico de falha recorrente, Gate 0 — Definicao, Gate 1 — Estrutura, Gate 2 — Confiabilidade, Gate 3 — Seguranca e governanca, Gate 4 — Evidencia de execucao, Portas de qualidade para pasta operacional

### Community 170 - "Pendências e suposições declaradas"
Cohesion: 0.50
Nodes (3): Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas

### Community 171 - "tags"
Cohesion: 0.50
Nodes (4): tags, environment, managed-by, team

### Community 172 - "Pendências e suposições declaradas"
Cohesion: 0.50
Nodes (3): Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas

### Community 173 - "Pendências e suposições declaradas"
Cohesion: 0.50
Nodes (3): Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas

### Community 174 - "describe_kind"
Cohesion: 0.17
Nodes (10): describe_kind(), 1. The request, 2. The automation (`platform/repositories/`), 3. Reading the templates (a new read-only tool), 4. The guide, the map and the core prompt, 5. Records, 6. Proof, Design (+2 more)

### Community 175 - "file_content"
Cohesion: 0.14
Nodes (8): bullets(), create_folder(), file_content(), load_blueprint(), main(), main(), validate_folder(), TestFolderScaffold

### Community 176 - "test_ecosystem.py"
Cohesion: 0.10
Nodes (20): _files(), find(), ids(), load(), _load(), _newest(), overview(), Task 1: The map says whether ADAP delivers it today (+12 more)

### Community 177 - "architect.py"
Cohesion: 0.31
Nodes (5): main(), mapped(), render(), rewrite(), validate()

### Community 178 - "test_repositories_automation.py"
Cohesion: 0.14
Nodes (21): - [ ] S5: Install with hashes, git(), github(), test_a_file_whose_path_does_not_match_its_content_is_refused_without_calls(), test_a_missing_team_fails_before_anything_is_created(), test_a_missing_template_fails_before_anything_is_created(), test_a_name_another_team_owns_fails_and_writes_nothing(), test_a_new_request_creates_a_private_repository_from_the_template() (+13 more)

### Community 179 - "list_components"
Cohesion: 0.22
Nodes (9): list_components(), 1. Where a rule lives, 2. The core, 4. The first guide: `new-service`, 5. Shared resources, 6. The map, 7. Records, The design (+1 more)

### Community 180 - "kro-clusterrole.yaml"
Cohesion: 0.18
Nodes (10): apiVersion, kind, rbac.kro.run/aggregate-to-controller, metadata, labels, name, rules, apiGroups (+2 more)

### Community 181 - "Create a New Agent"
Cohesion: 0.14
Nodes (12): 0. Select the development runtime, 2. Ground the design in agno docs, 3. Generate the agent file, 4. Register in `app/main.py`, 5. Manifest entry, 6. Reload the selected runtime, 7. Smoke test, 8. If it fails (+4 more)

### Community 182 - "context.py"
Cohesion: 0.18
Nodes (8): adoption_plan(), bullets(), guidance(), load_spec(), main(), render(), main(), show()

### Community 183 - "hashlib"
Cohesion: 0.24
Nodes (5): download(), test_a_download_whose_sha256_does_not_match_is_refused(), test_a_download_whose_sha256_matches_is_kept(), test_the_agent_still_cannot_propose_kubernetes_types(), test_the_workload_types_load_with_their_references_inlined()

### Community 184 - "adap-agentic — plan"
Cohesion: 0.29
Nodes (6): Active plans, adap-agentic — plan, Ideas, Next, Shipped, Someday / maybe

### Community 185 - "instructions"
Cohesion: 0.29
Nodes (5): instructions(), Task 4: The short core, 8. Proof, test_composition(), test_the_instructions_are_the_core_plus_one_line_per_guide()

### Community 186 - "Contrato de blueprint — versão 1.0"
Cohesion: 0.33
Nodes (6): Campos, Contrato de blueprint — versão 1.0, Exemplos e testes, Hermes adapter, Recomendacoes de desenho, Regras de path / overwrite

### Community 187 - "list_kinds"
Cohesion: 0.15
Nodes (11): list_kinds(), contracts/, ADR-0012: a repository is a request in the GitOps repository, carried out after the merge, Alternatives, Consequences, Context, Decision, Global Constraints (+3 more)

### Community 188 - "ADR-0011: one agent delivers every part, with a short core and a guide per capability"
Cohesion: 0.33
Nodes (6): ADR-0011: one agent delivers every part, with a short core and a guide per capability, Alternatives, Consequences, Context, Decision, What this replaces

### Community 189 - "validate_manifests"
Cohesion: 0.12
Nodes (17): list_policies(), validate_manifests(), ADR-0002: policy lock at the output, not a request catalog, Alternatives, Consequences, Context, Decision, Implementation (v0.2.0) (+9 more)

### Community 190 - "spec"
Cohesion: 0.25
Nodes (8): spec, config, cpu, environment, image, memory, port, team

### Community 191 - "Set Up the Platform"
Cohesion: 0.20
Nodes (10): 0. Read the manual, 1. Docker, 2. Environment, 3. Boot, 4. Prove it, 5. Connect the AgentOS UI, 6. Build their first agent, 7. Make it yours (+2 more)

### Community 192 - "yaml"
Cohesion: 0.12
Nodes (17): main(), load_policies(), _matches(), _path(), _policy_errors(), _schema_has(), unknown_fields(), 3.2 Guard and contract (+9 more)

### Community 198 - "ADR-0010: what a platform team shares is readable by every requester, with its Azure id"
Cohesion: 0.40
Nodes (5): ADR-0010: what a platform team shares is readable by every requester, with its Azure id, Alternatives, Consequences, Context, Decision

### Community 199 - "resources"
Cohesion: 0.29
Nodes (7): id, includeWhen, apiVersion, kind, spec, resources, schema

### Community 200 - "Hermes adapter and operational contract"
Cohesion: 0.33
Nodes (6): Evolution and recovery, Hermes adapter and operational contract, Layout mapping, Native availability versus capability, Test scope, What changed

### Community 201 - "test_guides.py"
Cohesion: 0.09
Nodes (16): _description(), _folders(), GuideError, index(), read(), test_a_description_is_one_line(), test_a_guide_without_a_description_is_refused(), test_no_guide_carries_the_generator_default_for_a_decision() (+8 more)

### Community 202 - "ADR-0004: versioned contracts for what crosses ADAP's boundaries"
Cohesion: 0.40
Nodes (5): ADR-0004: versioned contracts for what crosses ADAP's boundaries, Alternatives, Consequences, Context, Decision

### Community 203 - "Pendências e suposições declaradas"
Cohesion: 0.50
Nodes (3): Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas

### Community 207 - "platform/workloads/"
Cohesion: 0.40
Nodes (5): Install (once per environment cluster), platform/workloads/, Rollback, Validate, Where a workload lives

## Knowledge Gaps
- **2 isolated node(s):** `uv`, `AgentOS`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1444 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `describe_kind()` connect `describe_kind` to `tools.py`, `ADAP: entry point for coding agents`, `read_guide`, `_json`, `ADR-0004: versioned contracts for what crosses ADAP's boundaries`, `list_components`, `validate_manifests`, `list_kinds`, `ADR-0011: one agent delivers every part, with a short core and a guide per capability`, `schemas.py`, `test_contracts.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `propose()` (e.g. with `Reused code` and `Tasks (each: failing test → code → `pytest -q tests` → `./scripts/validate.sh` → commit → ledger)`) actually correct?**
  _`propose()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `uv`, `AgentOS` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `aws.py` be split into smaller, more focused modules?**
  _Cohesion score 0.060655737704918035 - nodes in this community are weakly interconnected._
- **Why does `AgentOS: The self-driving agent platform` connect `AgentOS: The self-driving agent platform` to `agno-template-readme.md`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `check()` (e.g. with `Task 1: ADAP's own kind in the type index and the guard` and `Tasks (each: failing test → code → `pytest -q tests` → `./scripts/validate.sh` → commit → ledger)`) actually correct?**
  _`check()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `render_motion_gif.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10782241014799154 - nodes in this community are weakly interconnected._