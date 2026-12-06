# adap-agentic repository base: implementation plan

> **For agents:** use superpowers:executing-plans (or subagent-driven-development) to follow this plan task by task. Steps use checkboxes (`- [ ]`).

**Goal:** deliver the repository base (Agno template + mandatory skills + context + plugins/MCP/memory + security/CI + AGENTS.md/READMEs), with no product code.

**Architecture:** the `agno-agi/agentos-docker` template (commit `0f29d2c`) is the root. Everything we add is versioned and referenced in `AGENTS.md`, the single entry point (`CLAUDE.md` links to it, as in the template). Each folder has one responsibility.

**Tech Stack:** Python 3.14, uv, Agno 3.1.12/AgentOS, Postgres, Docker Compose, Claude Code (project plugins, `.mcp.json`), graphifyy 0.9.126, projectmem 0.3.7, pre-commit 4.7.0 + gitleaks, GitHub Actions.

**Spec:** the "ADAP: initial repository base" document (Claude Doc approved on 2026-12-04, https://claude.ai/artifact/LZ1yXmGpfftSph1PQ44iZq).

## Global Constraints

- Public, organization-independent repo: no internal product, team, person, host, IP, tenant, subscription or repo in any file, commit or example.
- Every commit with author AND committer `iamalanabreu <317375711+iamalanabreu@users.noreply.github.com>`. If it differs, stop.
- Secrets never enter git; `example.env` only has names. `.claude/settings.json` denies `Read(./.env)` and `Read(./.env.*)`.
- Everything at project level, versioned and cited in `AGENTS.md`.
- `.agents/skills/` is the single place for development skills; `.claude/skills -> ../.agents/skills`.
- Workflows: `permissions: contents: read` at the top, actions pinned by SHA, `timeout-minutes` and `concurrency`, no `pull_request_target`.
- Out: agent code, domain skills, PRD, ADR, deploy, real credentials.

## Review Focus

1. New branch push (no upstream): the pre-push hooks must check the commits not yet on any remote, not only the staged diff.
2. Commit made in the GitHub web UI or a merge: the `noreply@github.com` committer is accepted only as committer, never as author.
3. Repository with no remote yet (first push): the gate must not pass empty by mistake.
4. Fresh clone without `claude` installed: `scripts/setup-claude.sh` fails with a clear message, with no silent partial effect.
5. Fork PR: no job with a secret runs; `@claude` from someone who is not OWNER/MEMBER/COLLABORATOR triggers nothing.

---

### Task 1: Template and identity

**Files:** copy of `agentos-docker` without `.git`; remove `.github/workflows/validate.yml` (replaced in Task 5).

- [ ] Copy the template to the root; list the real tree (7 skills: create-agent, create-evals, deploy-platform, extend-agent, improve, review-and-improve, setup-platform).
- [ ] Check `git var GIT_AUTHOR_IDENT` and `GIT_COMMITTER_IDENT` = the gate identity.
- [ ] `uv venv --python 3.14` and install `requirements.txt` + `.[dev]`; `bash scripts/validate.sh` passes.

### Task 2: Mandatory skills and beautify-github-readme

**Files:** `.agents/skills/{project-context-architect,agent-folder-architect,beautify-github-readme}/`.

- [ ] Copy the two provided skills (without `__pycache__`).
- [ ] Copy `skills/beautify-github-readme/` from commit `44492582b4ef6ce050c285bd58bef64a20a67945` (MIT) and include its LICENSE in the folder.
- [ ] Run `python -m unittest discover -s .agents/skills/agent-folder-architect/tests` → OK.

### Task 3: Project context

**Files:** `docs/context/CONTEXT.json`, generated `docs/context/adap/{INDEX,CONTEXT,BOUNDARIES}.md`, link in `AGENTS.md`.

- [ ] Write the spec with the prompt's fields (slug `adap`, kind `ai`, trust_domain `adap-public`, public data_classification).
- [ ] `context.py adopt-plan` → record digest; `adopt-apply --approve-sha256 <digest>`; `context.py validate` passes.

### Task 4: Plugins, MCP, graphify and projectmem

**Files:** `.claude/settings.json`, `.mcp.json`, `scripts/setup-claude.sh`, `pyproject.toml`, `requirements.txt`, `.gitignore`, `graphify-out/`, `.projectmem/`.

- [ ] Marketplaces confirmed at the source: `claude-plugins-official` (anthropics/claude-plugins-official, has `superpowers`), `ponytail` (DietrichGebert/ponytail), `claude-code-skills` (alirezarezvani/claude-skills, MIT: `pw`, `karpathy-coder`, `grill-me`).
- [ ] `enabledPlugins` with the 5; deny `.env`; keep the template's allow list.
- [ ] Idempotent `scripts/setup-claude.sh`: checks `claude`, installs the 5 with `--scope project`, runs `pre-commit install --hook-type pre-push`.
- [ ] `graphifyy==0.9.126` and `projectmem==0.3.7` (plus `pre-commit==4.7.0`, `pytest`) in the dev group; `graphify` installed in the project, `graphify-out/` generated and versioned.
- [ ] `pjm init`; merge what it writes into `CLAUDE.md` inside `AGENTS.md`; ignore `.projectmem/events.jsonl` and `.projectmem/watch.*`.
- [ ] `.mcp.json`: `agno-docs` (from the template), `context7` (http), `projectmem` (`uv run python -m projectmem.mcp_server`, no absolute path).

### Task 5: Security and CI

**Files:** `scripts/check-commit-identity.sh`, `scripts/scan-secrets.sh`, `tests/test_commit_identity.py`, `.pre-commit-config.yaml`, `.github/workflows/{ci,pr-lint,claude}.yml`, `.github/dependabot.yml`, `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/{bug-report,feature-request,config}.yml`.

**Interfaces:**
- `scripts/check-commit-identity.sh [rev-list args...]`: with no arguments uses `HEAD --not --remotes`; exits 1 listing each commit whose author ≠ the gate email or whose committer ∉ {gate email, `noreply@github.com`}; exits 1 if there is no git repo.
- `scripts/scan-secrets.sh`: runs `gitleaks git --redact` on the commits not yet pushed (same range).

- [ ] Test `tests/test_commit_identity.py` (temporary git repo): `test_accepts_gate_identity`, `test_rejects_other_author_email`, `test_rejects_other_committer_email`, `test_accepts_github_web_committer`, `test_rejects_github_web_as_author`, `test_checks_unpushed_commits_on_new_branch`.
- [ ] Run → fails (script does not exist); implement; run → passes.
- [ ] `.pre-commit-config.yaml`: gitleaks hook (entry = `scripts/scan-secrets.sh`) and a local identity hook, both `stages: [pre-push]`.
- [ ] `ci.yml`: jobs `validate` (validate.sh + pytest), `gitleaks`, `commit-identity` (PR base..head range or push before..sha).
- [ ] `pr-lint.yml` (feat/fix/docs/test/refactor/chore), `claude.yml` (limited to OWNER/MEMBER/COLLABORATOR, no pinned model).
- [ ] Verify: a test push with a fake secret is blocked; a commit with another email is blocked; `actionlint` accepts the workflows.

### Task 6: AGENTS.md and READMEs

**Files:** `AGENTS.md` (~120 lines), `README.md`, a short `README.md` in each top-level folder.

- [ ] AGENTS.md in the prompt's order: what it is · context · folder map · tools · rules · how to create a capability (agent-folder-architect, hermes layout) · verification.
- [ ] Root README in beautify-github-readme's README mode, Markdown + one deterministic SVG only; `audit_readme.py` runs.

### Task 7: Verification and PR

- [ ] Grep the diff for internal names and emails; `git log --format='%an <%ae> | %cn <%ce>'` shows only the gate.
- [ ] Commit on branch `claude/project-thread-hhtj3w`, push, PR to `main` (create `main` only with the owner's ok).
- [ ] Report: executed / verified / not tested / blocked, with evidence. Docker does not exist in this container, so `/health` stays "not tested".
