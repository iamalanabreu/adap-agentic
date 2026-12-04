# Graph Report - adap-agentic  (2026-12-04)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 410 nodes · 807 edges · 30 communities (16 shown, 14 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 23 edges (avg confidence: 0.87)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `03ea70cb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
- Community 17
- Community 18
- Community 19
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26

## God Nodes (most connected - your core abstractions)
1. `SandboxDeployment` - 19 edges
2. `file_content()` - 19 edges
3. `build_frames()` - 18 edges
4. `BlueprintError` - 16 edges
5. `SafetyError` - 14 edges
6. `SafetyError` - 14 edges
7. `apply_plan()` - 14 edges
8. `apply_plan()` - 14 edges
9. `TestFolderScaffold` - 13 edges
10. `fail()` - 13 edges

## Surprising Connections (you probably didn't know these)
- `attach_interfaces()` --references--> `AgentOS`  [EXTRACTED]
  app/interfaces.py → pyproject.toml
- `main()` --calls--> `default_model()`  [EXTRACTED]
  evals/__main__.py → app/settings.py
- `main()` --uses--> `BlueprintError`  [INFERRED]
  .agents/skills/agent-folder-architect/scripts/architect.py → .agents/skills/agent-folder-architect/scripts/scaffold.py
- `validate()` --uses--> `BlueprintError`  [INFERRED]
  .agents/skills/agent-folder-architect/scripts/architect.py → .agents/skills/agent-folder-architect/scripts/scaffold.py
- `main()` --uses--> `BlueprintError`  [INFERRED]
  .agents/skills/agent-folder-architect/scripts/validate_folder.py → .agents/skills/agent-folder-architect/scripts/scaffold.py

## Import Cycles
- None detected.

## Communities (30 total, 14 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.09
Nodes (21): main(), mapped(), render(), rewrite(), validate(), BlueprintError, bullets(), create_folder() (+13 more)

### Community 1 - "Community 1"
Cohesion: 0.08
Nodes (13): apply(), plan(), report_errors(), run_docker(), runtime_name(), SandboxDeployment, show_code(), show_connection() (+5 more)

### Community 2 - "Community 2"
Cohesion: 0.13
Nodes (25): build_frames(), choose_renderer(), command_path(), ease_out_cubic(), encode_gif(), extracted_layer(), fail(), find_path() (+17 more)

### Community 3 - "Community 3"
Cohesion: 0.07
Nodes (28): build, command, container_name, depends_on, env_file, environment, extra_hosts, image (+20 more)

### Community 4 - "Community 4"
Cohesion: 0.23
Nodes (16): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+8 more)

### Community 5 - "Community 5"
Cohesion: 0.24
Nodes (16): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+8 more)

### Community 6 - "Community 6"
Cohesion: 0.11
Nodes (6): create_claude_engineer(), create_codex_engineer(), agentcore_sandbox(), docker_sandbox(), sandbox_env(), sandbox_provider()

### Community 7 - "Community 7"
Cohesion: 0.21
Nodes (9): audit_svg(), local_target(), main(), adoption_plan(), bullets(), guidance(), load_spec(), main() (+1 more)

### Community 8 - "Community 8"
Cohesion: 0.12
Nodes (16): container_name, environment, image, networks, ports, restart, volumes, POSTGRES_DB (+8 more)

### Community 9 - "Community 9"
Cohesion: 0.16
Nodes (3): attach_interfaces(), mcp_auth(), AgentOS

### Community 10 - "Community 10"
Cohesion: 0.14
Nodes (13): description, quick_prompts, description, quick_prompts, description, quick_prompts, manifest, claude-engineer (+5 more)

### Community 12 - "Community 12"
Cohesion: 0.18
Nodes (3): default_model(), manager_model(), main()

### Community 13 - "Community 13"
Cohesion: 0.15
Nodes (12): command, environment, volumes, ports, AGENTOS_URL, AGNO_DEBUG, MCP_CONNECT_SECRET, RUNTIME_ENV (+4 more)

### Community 15 - "Community 15"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 16 - "Community 16"
Cohesion: 0.22
Nodes (8): interface, display_name, icon_large, icon_small, short_description, policy, allow_implicit_invocation, products

### Community 17 - "Community 17"
Cohesion: 0.40
Nodes (4): interface, default_prompt, display_name, short_description

## Knowledge Gaps
- **1 isolated node(s):** `AgentOS`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 186 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `file_content()` connect `Community 0` to `Community 7`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `file_content()` (e.g. with `.test_approved_example_requires_source_reference()` and `.test_expected_files_and_metadata()`) actually correct?**
  _`file_content()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AgentOS` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.09361393323657474 - nodes in this community are weakly interconnected._
- **Why does `apply_plan()` connect `Community 4` to `Community 5`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BlueprintError` (e.g. with `main()` and `validate()`) actually correct?**
  _`BlueprintError` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.0792156862745098 - nodes in this community are weakly interconnected._