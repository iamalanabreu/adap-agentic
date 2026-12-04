# Graph Report - adap-agentic  (2026-12-04)

## Corpus Check
- 43 files · ~51,888 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 6, .toml 1, .env 1)

## Summary
- 415 nodes · 811 edges · 31 communities (18 shown, 13 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3f7bafd9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- scaffold.py
- aws.py
- render_motion_gif.py
- agentos-api
- agent-folder-architect/scripts/safe_files.py
- project-context-architect/scripts/safe_files.py
- pathlib
- audit_readme.py
- agentos-db
- main.py
- manifest
- registry.py
- __main__.py
- environment
- db/__init__.py
- interface
- interface
- interface
- url.py
- engineers.py
- mcp_check.sh
- .mcp.json
- entrypoint.sh
- format.sh
- generate_requirements.sh
- validate.sh
- venv_setup.sh
- setup-claude.sh

## God Nodes (most connected - your core abstractions)
1. `file_content()` - 19 edges
2. `SandboxDeployment` - 19 edges
3. `build_frames()` - 18 edges
4. `BlueprintError` - 16 edges
5. `SafetyError` - 14 edges
6. `apply_plan()` - 14 edges
7. `SafetyError` - 14 edges
8. `apply_plan()` - 14 edges
9. `TestFolderScaffold` - 13 edges
10. `fail()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `attach_interfaces()` --references--> `AgentOS`  [EXTRACTED]
  app/interfaces.py → pyproject.toml
- `main()` --calls--> `default_model()`  [EXTRACTED]
  evals/__main__.py → app/settings.py
- `validate()` --uses--> `BlueprintError`  [INFERRED]
  .agents/skills/agent-folder-architect/scripts/architect.py → .agents/skills/agent-folder-architect/scripts/scaffold.py
- `main()` --uses--> `BlueprintError`  [INFERRED]
  .agents/skills/agent-folder-architect/scripts/architect.py → .agents/skills/agent-folder-architect/scripts/scaffold.py
- `main()` --uses--> `BlueprintError`  [INFERRED]
  .agents/skills/agent-folder-architect/scripts/validate_folder.py → .agents/skills/agent-folder-architect/scripts/scaffold.py

## Import Cycles
- None detected.

## Communities (31 total, 13 thin omitted)

### Community 0 - "scaffold.py"
Cohesion: 0.08
Nodes (27): main(), mapped(), render(), rewrite(), validate(), BlueprintError, bullets(), create_folder() (+19 more)

### Community 1 - "aws.py"
Cohesion: 0.08
Nodes (13): apply(), plan(), report_errors(), run_docker(), runtime_name(), SandboxDeployment, show_code(), show_connection() (+5 more)

### Community 2 - "render_motion_gif.py"
Cohesion: 0.13
Nodes (25): build_frames(), choose_renderer(), command_path(), ease_out_cubic(), encode_gif(), extracted_layer(), fail(), find_path() (+17 more)

### Community 3 - "agentos-api"
Cohesion: 0.07
Nodes (28): build, command, container_name, depends_on, env_file, environment, extra_hosts, image (+20 more)

### Community 4 - "agent-folder-architect/scripts/safe_files.py"
Cohesion: 0.22
Nodes (16): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+8 more)

### Community 5 - "project-context-architect/scripts/safe_files.py"
Cohesion: 0.25
Nodes (16): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+8 more)

### Community 6 - "pathlib"
Cohesion: 0.16
Nodes (4): agentcore_sandbox(), docker_sandbox(), sandbox_env(), sandbox_provider()

### Community 7 - "audit_readme.py"
Cohesion: 0.43
Nodes (3): audit_svg(), local_target(), main()

### Community 8 - "agentos-db"
Cohesion: 0.12
Nodes (16): container_name, environment, image, networks, ports, restart, volumes, POSTGRES_DB (+8 more)

### Community 9 - "main.py"
Cohesion: 0.16
Nodes (3): attach_interfaces(), mcp_auth(), AgentOS

### Community 10 - "manifest"
Cohesion: 0.14
Nodes (13): description, quick_prompts, description, quick_prompts, description, quick_prompts, manifest, claude-engineer (+5 more)

### Community 12 - "__main__.py"
Cohesion: 0.20
Nodes (3): default_model(), manager_model(), main()

### Community 13 - "environment"
Cohesion: 0.15
Nodes (12): command, environment, volumes, ports, AGENTOS_URL, AGNO_DEBUG, MCP_CONNECT_SECRET, RUNTIME_ENV (+4 more)

### Community 15 - "interface"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 16 - "interface"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 17 - "interface"
Cohesion: 0.40
Nodes (4): interface, default_prompt, display_name, short_description

### Community 19 - "engineers.py"
Cohesion: 0.18
Nodes (3): create_claude_engineer(), create_codex_engineer(), get_postgres_db()

### Community 21 - ".mcp.json"
Cohesion: 0.40
Nodes (4): uv, agno-docs, context7, projectmem

## Knowledge Gaps
- **2 isolated node(s):** `uv`, `AgentOS`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 189 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `apply_plan()` connect `project-context-architect/scripts/safe_files.py` to `agent-folder-architect/scripts/safe_files.py`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `file_content()` (e.g. with `.test_approved_example_requires_source_reference()` and `.test_expected_files_and_metadata()`) actually correct?**
  _`file_content()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `uv`, `AgentOS` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `scaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07886904761904762 - nodes in this community are weakly interconnected._
- **Are the 4 inferred relationships involving `BlueprintError` (e.g. with `main()` and `validate()`) actually correct?**
  _`BlueprintError` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `aws.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0792156862745098 - nodes in this community are weakly interconnected._
- **Should `render_motion_gif.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1282051282051282 - nodes in this community are weakly interconnected._