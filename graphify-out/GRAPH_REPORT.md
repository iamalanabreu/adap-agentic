# Graph Report - adap-agentic  (2026-12-04)

## Corpus Check
- 54 files · ~53,223 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 7, .toml 1, .env 1)

## Summary
- 593 nodes · 1018 edges · 43 communities (30 shown, 13 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 24 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2ed12c2d`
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
- steps
- test_commit_identity.py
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

## Communities (43 total, 13 thin omitted)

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
Cohesion: 0.04
Nodes (44): build, command, container_name, depends_on, env_file, environment, extra_hosts, image (+36 more)

### Community 4 - "agent-folder-architect/scripts/safe_files.py"
Cohesion: 0.24
Nodes (16): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+8 more)

### Community 5 - "project-context-architect/scripts/safe_files.py"
Cohesion: 0.24
Nodes (16): apply_plan(), canonical(), _check_expected(), create_tree(), digest(), load_plan(), make_plan(), plan_diff() (+8 more)

### Community 6 - "pathlib"
Cohesion: 0.17
Nodes (4): agentcore_sandbox(), docker_sandbox(), sandbox_env(), sandbox_provider()

### Community 7 - "steps"
Cohesion: 0.05
Nodes (42): concurrency, if, permissions, runs-on, steps, timeout-minutes, cancel-in-progress, group (+34 more)

### Community 8 - "test_commit_identity.py"
Cohesion: 0.25
Nodes (12): check(), commit(), git(), repo(), test_accepts_gate_identity(), test_accepts_github_web_committer(), test_checks_only_unpushed_commits(), test_explicit_range() (+4 more)

### Community 9 - "main.py"
Cohesion: 0.16
Nodes (3): attach_interfaces(), mcp_auth(), AgentOS

### Community 10 - "manifest"
Cohesion: 0.14
Nodes (13): description, quick_prompts, description, quick_prompts, description, quick_prompts, manifest, claude-engineer (+5 more)

### Community 12 - "__main__.py"
Cohesion: 0.13
Nodes (6): audit_svg(), local_target(), main(), default_model(), manager_model(), main()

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

## Knowledge Gaps
- **2 isolated node(s):** `AgentOS`, `uv`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 292 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `jobs` connect `ci.yml` to `commit-identity`, `gitleaks`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 7 inferred relationships involving `file_content()` (e.g. with `.test_approved_example_requires_source_reference()` and `.test_expected_files_and_metadata()`) actually correct?**
  _`file_content()` has 7 INFERRED edges - model-reasoned connections that need verification._
- **What connects `AgentOS`, `uv` to the rest of the system?**
  _2 weakly-connected nodes found - possible missing edges._
- **Should `scaffold.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07884615384615384 - nodes in this community are weakly interconnected._
- **Why does `gitleaks` connect `gitleaks` to `ci.yml`, `with`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BlueprintError` (e.g. with `main()` and `validate()`) actually correct?**
  _`BlueprintError` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `aws.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0792156862745098 - nodes in this community are weakly interconnected._