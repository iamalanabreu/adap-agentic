# Graph Report - adap-agentic  (2026-12-05)

## Corpus Check
- 153 files · ~65,337 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 7, .toml 1, .env 1)

## Summary
- 1360 nodes · 2061 edges · 97 communities (75 shown, 22 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 63 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7c48e75c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- scaffold.py
- aws.py
- render_motion_gif.py
- agentos-api
- agent-folder-architect/scripts/safe_files.py
- propose
- sandbox.py
- steps
- test_commit_identity.py
- main.py
- manifest
- registry.py
- adap.py
- environment
- spec
- interface
- interface
- interface
- spec
- test_guard.py
- mcp_check.sh
- projectmem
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
- schemas.py
- tools.py
- resourceRules
- agno-template-readme.md
- AgentOS: The self-driving agent platform
- resourceRules
- get_postgres_db
- Workflow
- spec
- README.md
- Cluster AKS
- Storage Account
- resourceRules
- Serviço API Management
- Create a New Agent
- resourceRules
- guard.py
- Writing README SVGs
- project-context-architect/SKILL.md
- AWS AgentCore sandbox
- Project-native hero
- adap_real.py
- gitops.py
- projectmem AI Instructions
- AgentOS your own Docker host template
- app/README.md
- evals/README.md
- Extend an Agent
- Set Up the Platform
- ADAP: porta de entrada para agentes de código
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
- adap-agentic — plan
- Guia de adaptacao por contexto
- Contrato de blueprint — versão 1.0
- README content architecture
- Hybrid SVG composition
- Deploy the Platform
- Project Map - adap-agentic
- Scaling guidance
- pull_request_template.md
- docs/README.md
- scripts/README.md
- tests/README.md

## God Nodes (most connected - your core abstractions)
1. `GuardError` - 19 edges
2. `check()` - 19 edges
3. `SandboxDeployment` - 19 edges
4. `file_content()` - 19 edges
5. `build_frames()` - 18 edges
6. `propose()` - 17 edges
7. `BlueprintError` - 16 edges
8. `Cluster AKS` - 15 edges
9. `Storage Account` - 15 edges
10. `Serviço API Management` - 15 edges

## Surprising Connections (you probably didn't know these)
- `Como ampliar o que o ADAP atende` --references--> `descrever_tipo()`  [INFERRED]
  AGENTS.md → adap/tools.py
- `Decisão` --references--> `abrir_pr_gitops()`  [INFERRED]
  docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md → adap/tools.py
- `Decisão proposta` --references--> `abrir_pr_gitops()`  [INFERRED]
  docs/adr/0002-trava-por-politica-na-saida.md → adap/tools.py
- `Fase 3: agente (`adap/tools.py`, `agents/adap.py`, `app/main.py`)` --references--> `abrir_pr_gitops()`  [INFERRED]
  docs/superpowers/plans/2026-12-04-nucleo-adap.md → adap/tools.py
- `plugins/` --references--> `descrever_tipo()`  [INFERRED]
  plugins/README.md → adap/tools.py

## Import Cycles
- None detected.

## Communities (97 total, 22 thin omitted)

### Community 0 - "scaffold.py"
Cohesion: 0.05
Nodes (41): Contexto da solicitação, Procedimento obrigatório, Prompt mestre — Criar uma pasta operacional inteligente, Regras de qualidade, Agent Folder Architect, main(), mapped(), render() (+33 more)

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
Cohesion: 0.11
Nodes (33): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+25 more)

### Community 5 - "propose"
Cohesion: 0.25
Nodes (10): propose(), call(), aks(), github_fake(), test_abre_pr_draft_com_um_commit(), test_entrada_invalida_nunca_chega_ao_github(), test_exige_justificativa(), test_mesma_demanda_gera_mesmo_branch() (+2 more)

### Community 6 - "sandbox.py"
Cohesion: 0.12
Nodes (6): create_claude_engineer(), create_codex_engineer(), agentcore_sandbox(), docker_sandbox(), sandbox_env(), sandbox_provider()

### Community 7 - "steps"
Cohesion: 0.05
Nodes (42): concurrency, if, permissions, runs-on, steps, timeout-minutes, cancel-in-progress, group (+34 more)

### Community 8 - "test_commit_identity.py"
Cohesion: 0.15
Nodes (22): Base do repositório adap-agentic: plano de implementação, Global Constraints, Review Focus, Tarefa 1: Template e identidade, Tarefa 2: Skills obrigatórias e beautify-github-readme, Tarefa 3: Contexto do projeto, Tarefa 4: Plugins, MCP, graphify e projectmem, Tarefa 5: Segurança e CI (+14 more)

### Community 9 - "main.py"
Cohesion: 0.18
Nodes (3): attach_interfaces(), mcp_auth(), AgentOS

### Community 10 - "manifest"
Cohesion: 0.12
Nodes (16): description, quick_prompts, description, quick_prompts, description, quick_prompts, description, quick_prompts (+8 more)

### Community 12 - "adap.py"
Cohesion: 0.14
Nodes (5): agents/, 1. Find the agent worth building, default_model(), manager_model(), main()

### Community 13 - "environment"
Cohesion: 0.15
Nodes (12): command, environment, volumes, ports, AGENTOS_URL, AGNO_DEBUG, MCP_CONNECT_SECRET, RUNTIME_ENV (+4 more)

### Community 14 - "spec"
Cohesion: 0.06
Nodes (37): enableAzureRBAC, managed, apiVersion, type, kind, metadata, name, enabled (+29 more)

### Community 15 - "interface"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 16 - "interface"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 17 - "interface"
Cohesion: 0.40
Nodes (4): interface, default_prompt, display_name, short_description

### Community 18 - "spec"
Cohesion: 0.06
Nodes (33): apiVersion, kind, metadata, name, name, id, template, apiVersion (+25 more)

### Community 19 - "test_guard.py"
Cohesion: 0.20
Nodes (10): check(), GuardError, _fill(), storage(), test_caminhos_dourados_viram_tipos_kro(), test_manifesto_valido_vira_arquivo(), test_politica_com_campo_ausente_falha_fechada(), test_recusa() (+2 more)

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

### Community 43 - "schemas.py"
Cohesion: 0.19
Nodes (10): bundle_path(), _cache_dir(), fetch(), index(), Kind, load_crds(), load_rgds(), _simple() (+2 more)

### Community 44 - "tools.py"
Cohesion: 0.21
Nodes (10): abrir_pr_gitops(), descrever_tipo(), _json(), listar_politicas(), listar_tipos(), _trim(), validar_manifestos(), Implementação (v0.2.0) (+2 more)

### Community 45 - "resourceRules"
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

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

### Community 51 - "spec"
Cohesion: 0.07
Nodes (30): apiVersion, kind, metadata, name, name, id, template, apiVersion (+22 more)

### Community 52 - "README.md"
Cohesion: 0.05
Nodes (38): adap/, ADR-0001: agente livre por dentro, travado na saída, Alternativas descartadas, Consequências, Contexto, Decisão, ADR-0002: trava por política na saída, não catálogo de demandas, Alternativas (+30 more)

### Community 53 - "Cluster AKS"
Cohesion: 0.07
Nodes (24): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas, Critérios objetivos de validacao (+16 more)

### Community 54 - "Storage Account"
Cohesion: 0.07
Nodes (24): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas, Critérios objetivos de validacao (+16 more)

### Community 55 - "resourceRules"
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

### Community 56 - "Serviço API Management"
Cohesion: 0.07
Nodes (24): Exemplos e calibração, Índice da caixa de ferramentas, Notas e aprendizado operacional, Registros reais, Informacoes pendentes, Pendências e suposições declaradas, Suposicoes não verificadas, Critérios objetivos de validacao (+16 more)

### Community 57 - "Create a New Agent"
Cohesion: 0.14
Nodes (12): 0. Select the development runtime, 2. Ground the design in agno docs, 3. Generate the agent file, 4. Register in `app/main.py`, 5. Manifest entry, 6. Reload the selected runtime, 7. Smoke test, 8. If it fails (+4 more)

### Community 58 - "resourceRules"
Cohesion: 0.12
Nodes (15): apiVersion, kind, resourceRules, metadata, name, apiGroups, apiVersions, operations (+7 more)

### Community 59 - "guard.py"
Cohesion: 0.22
Nodes (6): allowed_group(), load_policies(), _matches(), _policy_errors(), unknown_fields(), test_politicas_do_repo_sao_validating_admission_policy()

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
Cohesion: 0.23
Nodes (5): main(), model(), run_scenario(), Scenario, tool_calls()

### Community 66 - "projectmem AI Instructions"
Cohesion: 0.17
Nodes (11): Auto-Capture (active), Execution Rules, MANDATORY Triggers — You MUST act on these automatically, Minimal prompt for AI tools (Universal Mode), Pre-commit safety net, projectmem AI Instructions, Rules summary, Start of every session (+3 more)

### Community 67 - "AgentOS your own Docker host template"
Cohesion: 0.25
Nodes (8): AgentOS your own Docker host template, Coding agents and sandboxes, Local development, Production and saved state, Verification, Where changes belong, Workflows, Working rules

### Community 75 - "Extend an Agent"
Cohesion: 0.20
Nodes (10): 0. Select the development runtime, 1. Read the agent, 2. Resolve the requested change, 3. Ground the change, 4. Propose, then edit, 5. Reload the selected runtime, 6. Smoke test, 7. Loop or wrap up (+2 more)

### Community 76 - "Set Up the Platform"
Cohesion: 0.20
Nodes (10): 0. Read the manual, 1. Docker, 2. Environment, 3. Boot, 4. Prove it, 5. Connect the AgentOS UI, 6. Build their first agent, 7. Make it yours (+2 more)

### Community 77 - "ADAP: porta de entrada para agentes de código"
Cohesion: 0.22
Nodes (9): ADAP: porta de entrada para agentes de código, Como ampliar o que o ADAP atende, Como verificar, Ferramentas e quando usar cada uma, graphify, Mapa de pastas (uma responsabilidade por pasta), Primeiro uso num clone novo, projectmem (+1 more)

### Community 78 - "Fluxo obrigatorio"
Cohesion: 0.15
Nodes (12): 1. Entender a capacidade e o local, 2. Entrevista orientada a lacunas, 3. Projetar estrutura minima + extensoes contextualizadas, 4. Gerar blueprint rastreavel, 5. Criar sem destruir, 6. Provar o funcionamento, 7. Congelar o que foi aprovado, 8. Evoluir sem acumular lixo (+4 more)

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

### Community 92 - "adap-agentic — plan"
Cohesion: 0.29
Nodes (6): Active plans, adap-agentic — plan, Ideas, Next, Shipped, Someday / maybe

### Community 93 - "Guia de adaptacao por contexto"
Cohesion: 0.33
Nodes (5): Classificar antes de escolher arquivos, Fontes de verdade e conflitos, Guia de adaptacao por contexto, Matriz para selecionar arquivos, Permissoes e dados

### Community 94 - "Contrato de blueprint — versão 1.0"
Cohesion: 0.14
Nodes (12): Campos, Contrato de blueprint — versão 1.0, Exemplos e testes, Hermes adapter, Recomendacoes de desenho, Regras de path / overwrite, Evolution and recovery, Hermes adapter and operational contract (+4 more)

### Community 97 - "README content architecture"
Cohesion: 0.33
Nodes (5): Editing rules, Plain-language sequence, README content architecture, The first-screen test, Visual-to-text division

### Community 98 - "Hybrid SVG composition"
Cohesion: 0.33
Nodes (6): Chroma-key subject brief, Composition rules, Hybrid SVG composition, Output contract, Production sequence, Validation

### Community 106 - "Deploy the Platform"
Cohesion: 0.40
Nodes (5): 1. Prepare, 2. Choose first deployment or update, 3. Complete authentication and settings, 4. Verify and hand over, Deploy the Platform

### Community 107 - "Project Map - adap-agentic"
Cohesion: 0.40
Nodes (4): Project Map - adap-agentic, Project purpose, Stack, Structure

### Community 109 - "Scaling guidance"
Cohesion: 0.50
Nodes (4): Initial deployment, Optional multi-replica architecture, Scaling guidance, Verify before increasing replicas

### Community 110 - "pull_request_template.md"
Cohesion: 0.50
Nodes (3): Checklist, Resumo, Tipo de mudança

## Knowledge Gaps
- **2 isolated node(s):** `uv`, `AgentOS`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 772 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `ci.yml` to `commit-identity`, `gitleaks`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `GuardError` (e.g. with `abrir_pr_gitops()` and `validar_manifestos()`) actually correct?**
  _`GuardError` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `uv`, `AgentOS` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `scaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05307797537619699 - nodes in this community are weakly interconnected._
- **Why does `Run coding agents on AgentOS` connect `AWS AgentCore sandbox` to `agno-template-readme.md`?**
  _High betweenness centrality (0.010) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `file_content()` (e.g. with `.test_approved_example_requires_source_reference()` and `.test_expected_files_and_metadata()`) actually correct?**
  _`file_content()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **Should `aws.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08418367346938775 - nodes in this community are weakly interconnected._