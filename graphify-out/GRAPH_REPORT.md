# Graph Report - adap-agentic  (2026-12-11)

## Corpus Check
- 182 files · ~77,459 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 11 file(s) not represented in the graph (top: (none) 8, .toml 1, .jsonl 1)

## Summary
- 1739 nodes · 2756 edges · 148 communities (122 shown, 26 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 96 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d0e0a8d0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- scaffold.py
- aws.py
- render_motion_gif.py
- agentos-api
- agent-folder-architect/scripts/safe_files.py
- httpx
- sandbox.py
- steps
- test_commit_identity.py
- main.py
- manifest
- ADR-0003: knowledge base with citations
- default_model
- environment
- propose
- interface
- interface
- interface
- resourceRules
- guard.py
- mcp_check.sh
- .mcp.json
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
- env
- on
- commit-identity
- concurrency
- scan-secrets.sh
- AGENTS.md
- _json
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
- aks-cluster/SKILL.md
- Create a New Agent
- apim-service/SKILL.md
- Writing README SVGs
- project-context-architect/SKILL.md
- AWS AgentCore sandbox
- Project-native hero
- adap_real.py
- settings.py
- projectmem AI Instructions
- json
- private-storage.yaml
- resourceRules
- spec
- spec
- json
- spec
- storage-account/assets/platform/rgd.yaml
- Extend an Agent
- Set Up the Platform
- ADAP: entry point for coding agents
- Fluxo obrigatorio
- Portas de qualidade para pasta operacional
- GitHub-safe README motion
- Theme-specific visual direction
- Create Evals
- Improve
- projectmem - adap-agentic
- beautify-github-readme/SKILL.md
- GitHub README canvas
- Optional showcase contribution
- storage-account/SKILL.md
- ADR-0002: policy lock at the output, not a request catalog
- spec
- Plan: ADAP core on Agno (v0.1.0)
- adap-agentic — plan
- Guia de adaptacao por contexto
- Contrato de blueprint — versão 1.0
- db/__init__.py
- file_content
- README content architecture
- Hybrid SVG composition
- template
- schema
- spec
- template
- schema
- Runbook: ADAP end to end
- tags
- Deploy the Platform
- Project Map - adap-agentic
- Pendências e suposições declaradas
- Scaling guidance
- pull_request_template.md
- tags
- Pendências e suposições declaradas
- Pendências e suposições declaradas
- resourceRules
- docs/README.md
- context.py
- tests/README.md
- resourceRules
- resourceRules
- resourceRules
- spec
- spec
- PrivateEndpointsPrivateDnsZoneGroup financedata-blob-dns
- tags
- ADR-0006: the GitOps repository is the catalog
- open_gitops_pr
- aks-cluster/assets/platform/rgd.yaml
- apim-service/assets/platform/rgd.yaml
- armId
- ADR-0001: agent free inside, locked at the output
- engineers.py
- test_agent.py
- ADR-0005: structure of the ADAP agent on Agno
- Agent Folder Architect
- AgentOS your own Docker host template
- Prompt mestre — Criar uma pasta operacional inteligente
- Hermes adapter and operational contract
- agent-folder-architect/SKILL.md
- Agent Folder Architect
- 0001-e2e-duplicate-not-detected-model-called-list-ins.md
- re
- _trim
- app/README.md
- 0002-real-model-evals-gateway-model-redis-without-gol.md

## God Nodes (most connected - your core abstractions)
1. `propose()` - 28 edges
2. `GuardError` - 23 edges
3. `check()` - 23 edges
4. `SandboxDeployment` - 19 edges
5. `create_adap()` - 19 edges
6. `file_content()` - 19 edges
7. `open_gitops_pr()` - 19 edges
8. `build_frames()` - 18 edges
9. `BlueprintError` - 16 edges
10. `read()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `Folder map (one responsibility per folder)` --references--> `create_adap()`  [INFERRED]
  AGENTS.md → agents/adap/__init__.py
- `How to extend what ADAP serves` --references--> `describe_kind()`  [INFERRED]
  AGENTS.md → adap/tools.py
- `Debt` --references--> `open_gitops_pr()`  [INFERRED]
  docs/debt.md → adap/tools.py
- `Structure` --references--> `create_adap()`  [INFERRED]
  .projectmem/PROJECT_MAP.md → agents/adap/__init__.py
- `1. Configure AWS` --references--> `plan()`  [INFERRED]
  docs/harnesses.md → scripts/aws.py

## Import Cycles
- None detected.

## Communities (148 total, 26 thin omitted)

### Community 0 - "scaffold.py"
Cohesion: 0.18
Nodes (16): main(), mapped(), render(), rewrite(), validate(), BlueprintError, create_folder(), get_objects() (+8 more)

### Community 1 - "aws.py"
Cohesion: 0.08
Nodes (13): apply(), plan(), report_errors(), run_docker(), runtime_name(), SandboxDeployment, show_code(), show_connection() (+5 more)

### Community 2 - "render_motion_gif.py"
Cohesion: 0.13
Nodes (25): build_frames(), choose_renderer(), command_path(), ease_out_cubic(), encode_gif(), extracted_layer(), fail(), find_path() (+17 more)

### Community 3 - "agentos-api"
Cohesion: 0.04
Nodes (44): build, command, container_name, depends_on, env_file, environment, extra_hosts, image (+36 more)

### Community 4 - "agent-folder-architect/scripts/safe_files.py"
Cohesion: 0.13
Nodes (32): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+24 more)

### Community 5 - "httpx"
Cohesion: 0.14
Nodes (12): _instance(), instances(), _wanted(), github_fake(), read(), test_filters_by_team_and_kind(), test_kind_filter_matches_part_of_the_kind(), test_only_reads() (+4 more)

### Community 6 - "sandbox.py"
Cohesion: 0.20
Nodes (4): agentcore_sandbox(), docker_sandbox(), sandbox_env(), sandbox_provider()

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

### Community 11 - "ADR-0003: knowledge base with citations"
Cohesion: 0.18
Nodes (9): create_knowledge(), ADR-0003: knowledge base with citations, Alternatives, Consequences, Context, Decision, First delivery, Implementation (v0.2.0) (+1 more)

### Community 12 - "default_model"
Cohesion: 0.20
Nodes (5): agents/, 1. Find the agent worth building, default_model(), manager_model(), main()

### Community 13 - "environment"
Cohesion: 0.15
Nodes (12): command, environment, volumes, ports, AGENTOS_URL, AGNO_DEBUG, MCP_CONNECT_SECRET, RUNTIME_ENV (+4 more)

### Community 14 - "propose"
Cohesion: 0.08
Nodes (37): errors(), standard(), standard_path(), _check(), _has_standard(), propose(), describe_kind(), knowledge/standards/ (+29 more)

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
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

### Community 19 - "guard.py"
Cohesion: 0.06
Nodes (39): bindings(), main(), call(), allowed_group(), check(), GuardError, load_policies(), _matches() (+31 more)

### Community 21 - ".mcp.json"
Cohesion: 0.40
Nodes (4): uv, agno-docs, context7, projectmem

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

### Community 38 - "env"
Cohesion: 0.33
Nodes (6): GITHUB_TOKEN, PR_BASE, PR_HEAD, PUSH_BEFORE, PUSH_SHA, env

### Community 39 - "on"
Cohesion: 0.40
Nodes (5): on, pull_request, push, branches, branches

### Community 40 - "commit-identity"
Cohesion: 0.50
Nodes (4): name, runs-on, timeout-minutes, commit-identity

### Community 41 - "concurrency"
Cohesion: 0.67
Nodes (3): concurrency, cancel-in-progress, group

### Community 43 - "AGENTS.md"
Cohesion: 0.15
Nodes (10): adap/, contracts/, Debt, platform/, First session, How it works, License, Verify (+2 more)

### Community 44 - "_json"
Cohesion: 0.31
Nodes (6): _json(), list_kinds(), list_policies(), validate_manifests(), Implementation (v0.2.0), test_read_tools_answer()

### Community 45 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 47 - "AgentOS: The self-driving agent platform"
Cohesion: 0.10
Nodes (21): 1. Configure the host, 1. Start the platform, 2. Connect the UI, 2. Set up authentication, 3. Build your first agent, 3. Start the production services, AgentOS: The self-driving agent platform, Build and improve your agents (+13 more)

### Community 48 - "resourceRules"
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

### Community 49 - "get_postgres_db"
Cohesion: 0.18
Nodes (8): 1. Establish the scope, 2. Compare declarations, documentation and behavior, 3. Verify proportionately, 4. Report, Review and Improve, get_postgres_db(), db/, Agents and storage

### Community 50 - "Workflow"
Cohesion: 0.12
Nodes (16): 10. Hand off safely, 1. Confirm the mode before editing, 2. Inspect before designing, 3. Confirm the visual implementation before creating hero-like assets, 4. Extract the project story, 5. Define a theme-specific visual system, 6. Execute only the selected mode, 7. Build the visual layer (+8 more)

### Community 51 - "resourceRules"
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

### Community 52 - "ADAP — Agentic Developer Autonomy Platform"
Cohesion: 0.14
Nodes (11): Context boundaries: adap, Acceptance contract, ADAP — Agentic Developer Autonomy Platform, Authorized scope, Constraints, Declared technology decisions, Execution state, Non-goals (+3 more)

### Community 53 - "AKS cluster"
Cohesion: 0.13
Nodes (15): Acionamento, AKS cluster, Ações sujeitas a aprovação, Contexto e fonte de verdade, Decisões condicionais, Entradas e validação inicial, Entregáveis e aceite, Limites operacionais (+7 more)

### Community 54 - "API Management service"
Cohesion: 0.13
Nodes (15): Acionamento, API Management service, Ações sujeitas a aprovação, Contexto e fonte de verdade, Decisões condicionais, Entradas e validação inicial, Entregáveis e aceite, Limites operacionais (+7 more)

### Community 55 - "Storage Account"
Cohesion: 0.13
Nodes (15): Acionamento, Ações sujeitas a aprovação, Contexto e fonte de verdade, Decisões condicionais, Entradas e validação inicial, Entregáveis e aceite, Limites operacionais, Portable resource manifest (+7 more)

### Community 56 - "aks-cluster/SKILL.md"
Cohesion: 0.24
Nodes (6): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Critérios objetivos de validacao, Protocolo de execução

### Community 57 - "Create a New Agent"
Cohesion: 0.14
Nodes (12): 0. Select the development runtime, 2. Ground the design in agno docs, 3. Generate the agent file, 4. Register in `app/main.py`, 5. Manifest entry, 6. Reload the selected runtime, 7. Smoke test, 8. If it fails (+4 more)

### Community 58 - "apim-service/SKILL.md"
Cohesion: 0.24
Nodes (6): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Critérios objetivos de validacao, Protocolo de execução

### Community 60 - "Writing README SVGs"
Cohesion: 0.15
Nodes (13): Build in this order, Choose hand-authored SVG or a layout engine deliberately, Decide between SVG and raster, Design for the rendered width, Draw project material, not tech decoration, Embed in README, Handle typography deliberately, Make compact attribution feel native (+5 more)

### Community 61 - "project-context-architect/SKILL.md"
Cohesion: 0.15
Nodes (9): Project Context Architect, Safe adoption, Project context input, Acceptance, Decision contract, Project Context Architect, Resources, Terminal commands (+1 more)

### Community 62 - "AWS AgentCore sandbox"
Cohesion: 0.15
Nodes (13): 1. Configure AWS, 2. Create the resources, 3. Create credentials for your API, 4. Connect and deploy, 5. Try a coding agent, Add agents for more repositories, AWS AgentCore sandbox, Enable a coding agent (+5 more)

### Community 63 - "Project-native hero"
Cohesion: 0.17
Nodes (11): Choose a composition mode, Choose how identity and proof meet, Choose typography from the project, Combine title and demonstration, Example translations, One-board hero, Project-native hero, Start from five facts (+3 more)

### Community 64 - "adap_real.py"
Cohesion: 0.21
Nodes (6): main(), model(), run_scenario(), Scenario, tool_calls(), answer()

### Community 66 - "projectmem AI Instructions"
Cohesion: 0.17
Nodes (11): Auto-Capture (active), Execution Rules, MANDATORY Triggers — You MUST act on these automatically, Minimal prompt for AI tools (Universal Mode), Pre-commit safety net, projectmem AI Instructions, Rules summary, Start of every session (+3 more)

### Community 67 - "json"
Cohesion: 0.11
Nodes (14): allowed(), _cache_dir(), DocsError, _excerpt(), read(), search(), _text(), read_docs() (+6 more)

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

### Community 72 - "json"
Cohesion: 0.11
Nodes (7): _validator(), _git(), _push_git(), main(), show(), test_errors_come_back_as_text_for_the_model_to_fix(), test_inventory_errors_come_back_as_text()

### Community 73 - "spec"
Cohesion: 0.18
Nodes (13): name, spec, capacity, name, environment, location, owner, publicNetworkAccess (+5 more)

### Community 74 - "storage-account/assets/platform/rgd.yaml"
Cohesion: 0.15
Nodes (13): adap.io/public-network-exception, apiVersion, kind, metadata, annotations, name, id, template (+5 more)

### Community 75 - "Extend an Agent"
Cohesion: 0.20
Nodes (10): 0. Select the development runtime, 1. Read the agent, 2. Resolve the requested change, 3. Ground the change, 4. Propose, then edit, 5. Reload the selected runtime, 6. Smoke test, 7. Loop or wrap up (+2 more)

### Community 76 - "Set Up the Platform"
Cohesion: 0.20
Nodes (10): 0. Read the manual, 1. Docker, 2. Environment, 3. Boot, 4. Prove it, 5. Connect the AgentOS UI, 6. Build their first agent, 7. Make it yours (+2 more)

### Community 77 - "ADAP: entry point for coding agents"
Cohesion: 0.22
Nodes (9): ADAP: entry point for coding agents, First use in a fresh clone, Folder map (one responsibility per folder), graphify, How to extend what ADAP serves, How to verify, projectmem, Rules (+1 more)

### Community 78 - "Fluxo obrigatorio"
Cohesion: 0.22
Nodes (9): 1. Entender a capacidade e o local, 2. Entrevista orientada a lacunas, 3. Projetar estrutura minima + extensoes contextualizadas, 4. Gerar blueprint rastreavel, 5. Criar sem destruir, 6. Provar o funcionamento, 7. Congelar o que foi aprovado, 8. Evoluir sem acumular lixo (+1 more)

### Community 79 - "Portas de qualidade para pasta operacional"
Cohesion: 0.25
Nodes (7): Diagnostico de falha recorrente, Gate 0 — Definicao, Gate 1 — Estrutura, Gate 2 — Confiabilidade, Gate 3 — Seguranca e governanca, Gate 4 — Evidencia de execucao, Portas de qualidade para pasta operacional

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

### Community 88 - "storage-account/SKILL.md"
Cohesion: 0.24
Nodes (6): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Critérios objetivos de validacao, Protocolo de execução

### Community 89 - "ADR-0002: policy lock at the output, not a request catalog"
Cohesion: 0.40
Nodes (5): ADR-0002: policy lock at the output, not a request catalog, Alternatives, Consequences, Context, Decision

### Community 90 - "spec"
Cohesion: 0.25
Nodes (8): apiVersion, kind, spec, environment, location, redundancy, schema, team

### Community 91 - "Plan: ADAP core on Agno (v0.1.0)"
Cohesion: 0.29
Nodes (7): Phase 0: decision and context, Phase 1: requests as data (`adap/catalog.py`), Phase 2: locked output (`adap/gitops.py`), Phase 3: agent (`adap/tools.py`, `agents/adap.py`, `app/main.py`), Phase 4: initial plugins (agent-folder-architect, hermes layout), Phase 5: wrap-up, Plan: ADAP core on Agno (v0.1.0)

### Community 92 - "adap-agentic — plan"
Cohesion: 0.29
Nodes (6): Active plans, adap-agentic — plan, Ideas, Next, Shipped, Someday / maybe

### Community 93 - "Guia de adaptacao por contexto"
Cohesion: 0.33
Nodes (5): Classificar antes de escolher arquivos, Fontes de verdade e conflitos, Guia de adaptacao por contexto, Matriz para selecionar arquivos, Permissoes e dados

### Community 94 - "Contrato de blueprint — versão 1.0"
Cohesion: 0.33
Nodes (6): Campos, Contrato de blueprint — versão 1.0, Exemplos e testes, Hermes adapter, Recomendacoes de desenho, Regras de path / overwrite

### Community 96 - "file_content"
Cohesion: 0.15
Nodes (5): bullets(), file_content(), main(), validate_folder(), TestFolderScaffold

### Community 97 - "README content architecture"
Cohesion: 0.33
Nodes (5): Editing rules, Plain-language sequence, README content architecture, The first-screen test, Visual-to-text division

### Community 98 - "Hybrid SVG composition"
Cohesion: 0.33
Nodes (6): Chroma-key subject brief, Composition rules, Hybrid SVG composition, Output contract, Production sequence, Validation

### Community 99 - "template"
Cohesion: 0.33
Nodes (6): adap.io/public-network-exception, annotations, template, apiVersion, kind, metadata

### Community 100 - "schema"
Cohesion: 0.33
Nodes (6): id, apiVersion, kind, spec, resources, schema

### Community 101 - "spec"
Cohesion: 0.33
Nodes (6): spec, environment, location, nodeCount, team, vmSize

### Community 102 - "template"
Cohesion: 0.33
Nodes (6): adap.io/public-network-exception, annotations, template, apiVersion, kind, metadata

### Community 103 - "schema"
Cohesion: 0.33
Nodes (6): id, apiVersion, kind, spec, resources, schema

### Community 104 - "Runbook: ADAP end to end"
Cohesion: 0.20
Nodes (10): list_instances(), 1. AgentOS with Postgres, 2. The flow, as a requester and as the reviewer, 3. Real-model evals, 4. Cluster: policies and golden paths, Evidence (2026-12-11), Limits found, Prerequisites (+2 more)

### Community 105 - "tags"
Cohesion: 0.50
Nodes (4): tags, environment, managed-by, team

### Community 106 - "Deploy the Platform"
Cohesion: 0.40
Nodes (5): 1. Prepare, 2. Choose first deployment or update, 3. Complete authentication and settings, 4. Verify and hand over, Deploy the Platform

### Community 107 - "Project Map - adap-agentic"
Cohesion: 0.29
Nodes (6): Project Map - adap-agentic, Project purpose, Relationships, Stack, Structure, Suggested first reads

### Community 108 - "Pendências e suposições declaradas"
Cohesion: 0.50
Nodes (3): Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas

### Community 109 - "Scaling guidance"
Cohesion: 0.50
Nodes (4): Initial deployment, Optional multi-replica architecture, Scaling guidance, Verify before increasing replicas

### Community 110 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Checklist, Summary, Type of change

### Community 111 - "tags"
Cohesion: 0.50
Nodes (4): tags, environment, managed-by, team

### Community 112 - "Pendências e suposições declaradas"
Cohesion: 0.50
Nodes (3): Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas

### Community 113 - "Pendências e suposições declaradas"
Cohesion: 0.50
Nodes (3): Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas

### Community 114 - "resourceRules"
Cohesion: 0.11
Nodes (17): adap.io/when-schema-has, apiVersion, kind, resourceRules, metadata, annotations, name, apiGroups (+9 more)

### Community 116 - "context.py"
Cohesion: 0.36
Nodes (6): adoption_plan(), bullets(), guidance(), load_spec(), main(), render()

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

### Community 128 - "open_gitops_pr"
Cohesion: 0.33
Nodes (6): open_gitops_pr(), ADR-0004: versioned contracts for what crosses ADAP's boundaries, Alternatives, Consequences, Context, Decision

### Community 129 - "aks-cluster/assets/platform/rgd.yaml"
Cohesion: 0.40
Nodes (4): apiVersion, kind, metadata, name

### Community 130 - "apim-service/assets/platform/rgd.yaml"
Cohesion: 0.40
Nodes (4): apiVersion, kind, metadata, name

### Community 131 - "armId"
Cohesion: 0.40
Nodes (5): armId, subnet, virtualNetwork, reference, reference

### Community 132 - "ADR-0001: agent free inside, locked at the output"
Cohesion: 0.40
Nodes (5): ADR-0001: agent free inside, locked at the output, Consequences, Context, Decision, Rejected alternatives

### Community 134 - "test_agent.py"
Cohesion: 0.13
Nodes (9): create_adap(), create_learning(), fake_model(), system_prompt(), test_composition(), test_confirmed_write_simulates_without_gitops_credentials(), test_memory_belongs_to_one_requester(), test_the_write_pauses_for_a_human_and_runs_only_after_confirmation() (+1 more)

### Community 135 - "ADR-0005: structure of the ADAP agent on Agno"
Cohesion: 0.50
Nodes (4): ADR-0005: structure of the ADAP agent on Agno, Consequences, Context, Decision

### Community 136 - "Agent Folder Architect"
Cohesion: 0.33
Nodes (6): Agent Folder Architect, Commands through the terminal tool, Persistent routing contract, Pitfalls and stop conditions, Procedure, Verification and resources

### Community 138 - "AgentOS your own Docker host template"
Cohesion: 0.25
Nodes (8): AgentOS your own Docker host template, Coding agents and sandboxes, Local development, Production and saved state, Verification, Where changes belong, Workflows, Working rules

### Community 139 - "Prompt mestre — Criar uma pasta operacional inteligente"
Cohesion: 0.40
Nodes (4): Contexto da solicitação, Procedimento obrigatório, Prompt mestre — Criar uma pasta operacional inteligente, Regras de qualidade

### Community 140 - "Hermes adapter and operational contract"
Cohesion: 0.33
Nodes (6): Evolution and recovery, Hermes adapter and operational contract, Layout mapping, Native availability versus capability, Test scope, What changed

### Community 142 - "Agent Folder Architect"
Cohesion: 0.50
Nodes (3): Agent Folder Architect, Entrega esperada, Regras essenciais

### Community 144 - "re"
Cohesion: 0.48
Nodes (3): audit_svg(), local_target(), main()

## Knowledge Gaps
- **2 isolated node(s):** `uv`, `AgentOS`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 946 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `open_gitops_pr()` connect `open_gitops_pr` to `ADR-0001: agent free inside, locked at the output`, `ADR-0005: structure of the ADAP agent on Agno`, `json`, `Runbook: ADAP end to end`, `AGENTS.md`, `_json`, `ADR-0003: knowledge base with citations`, `propose`, `ADR-0002: policy lock at the output, not a request catalog`, `Plan: ADAP core on Agno (v0.1.0)`, `adap-agentic — plan`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `GuardError` (e.g. with `test_golden_paths_become_kro_types()` and `test_policy_with_missing_field_fails_closed()`) actually correct?**
  _`GuardError` has 6 INFERRED edges - model-reasoned connections that need verification._
- **What connects `uv`, `AgentOS` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `aws.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08418367346938775 - nodes in this community are weakly interconnected._
- **Why does `propose()` connect `propose` to `open_gitops_pr`, `render_motion_gif.py`, `json`, `json`, `guard.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **Should `render_motion_gif.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12685560053981107 - nodes in this community are weakly interconnected._
- **Why does `jobs` connect `ci.yml` to `commit-identity`, `gitleaks`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._