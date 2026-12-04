# Base do repositório adap-agentic: plano de implementação

> **Para agentes:** use superpowers:executing-plans (ou subagent-driven-development) para seguir este plano tarefa a tarefa. Os passos usam checkbox (`- [ ]`).

**Goal:** entregar a base do repositório (template Agno + skills obrigatórias + contexto + plugins/MCP/memória + segurança/CI + AGENTS.md/READMEs), sem código de produto.

**Architecture:** o template `agno-agi/agentos-docker` (commit `0f29d2c`) é a raiz. Tudo o que acrescentamos fica versionado e referenciado no `AGENTS.md`, que é a porta de entrada única (`CLAUDE.md` é link para ele, como no template). Cada pasta tem uma responsabilidade.

**Tech Stack:** Python 3.14, uv, Agno 3.1.12/AgentOS, Postgres, Docker Compose, Claude Code (plugins de projeto, `.mcp.json`), graphifyy 0.9.126, projectmem 0.3.7, pre-commit 4.7.0 + gitleaks, GitHub Actions.

**Spec:** documento "ADAP: base inicial do repositório" (Claude Doc aprovado em 2026-12-04, https://claude.ai/artifact/LZ1yXmGpfftSph1PQ44iZq).

## Global Constraints

- Repo público e independente de organização: nenhum produto, time, pessoa, host, IP, tenant, subscription ou repo interno em arquivo, commit ou exemplo.
- Todo commit com autor E committer `iamalanabreu <317375711+iamalanabreu@users.noreply.github.com>`. Se divergir, pare.
- Segredos nunca entram no git; `example.env` só com nomes. `.claude/settings.json` nega `Read(./.env)` e `Read(./.env.*)`.
- Tudo no nível do projeto, versionado e citado no `AGENTS.md`.
- `.agents/skills/` é o lugar único de skills de desenvolvimento; `.claude/skills -> ../.agents/skills`.
- Workflows: `permissions: contents: read` no topo, actions fixadas por SHA, `timeout-minutes` e `concurrency`, sem `pull_request_target`.
- Fora: código do agente, skills de domínio, PRD, ADR, deploy, credenciais reais.

## Review Focus

1. Push de branch nova (sem upstream): os hooks de pre-push precisam checar os commits que ainda não estão em nenhum remoto, não só o diff staged.
2. Commit feito pela interface do GitHub ou merge: committer `noreply@github.com` é aceito só como committer, nunca como autor.
3. Repositório sem nenhum remoto ainda (primeiro push): o gate não pode passar vazio por engano.
4. Clone novo sem `claude` instalado: `scripts/setup-claude.sh` falha com mensagem clara, sem efeito parcial silencioso.
5. PR de fork: nenhum job com secret roda; `@claude` de quem não é OWNER/MEMBER/COLLABORATOR não dispara nada.

---

### Tarefa 1: Template e identidade

**Files:** cópia de `agentos-docker` sem `.git`; remove `.github/workflows/validate.yml` (substituído na Tarefa 5).

- [ ] Copiar o template para a raiz; listar a árvore real (7 skills: create-agent, create-evals, deploy-platform, extend-agent, improve, review-and-improve, setup-platform).
- [ ] Conferir `git var GIT_AUTHOR_IDENT` e `GIT_COMMITTER_IDENT` = identidade do gate.
- [ ] `uv venv --python 3.14` e instalar `requirements.txt` + `.[dev]`; `bash scripts/validate.sh` passa.

### Tarefa 2: Skills obrigatórias e beautify-github-readme

**Files:** `.agents/skills/{project-context-architect,agent-folder-architect,beautify-github-readme}/`.

- [ ] Copiar as duas skills enviadas (sem `__pycache__`).
- [ ] Copiar `skills/beautify-github-readme/` do commit `44492582b4ef6ce050c285bd58bef64a20a67945` (MIT) e incluir o LICENSE dela na pasta.
- [ ] Rodar `python -m unittest discover -s .agents/skills/agent-folder-architect/tests` → OK.

### Tarefa 3: Contexto do projeto

**Files:** `docs/context/CONTEXT.json`, gerados `docs/context/adap/{INDEX,CONTEXT,BOUNDARIES}.md`, link no `AGENTS.md`.

- [ ] Escrever o spec com os campos do prompt (slug `adap`, kind `ai`, trust_domain `adap-public`, data_classification pública).
- [ ] `context.py adopt-plan` → registrar digest; `adopt-apply --approve-sha256 <digest>`; `context.py validate` passa.

### Tarefa 4: Plugins, MCP, graphify e projectmem

**Files:** `.claude/settings.json`, `.mcp.json`, `scripts/setup-claude.sh`, `pyproject.toml`, `requirements.txt`, `.gitignore`, `graphify-out/`, `.projectmem/`.

- [ ] Marketplaces confirmados na fonte: `claude-plugins-official` (anthropics/claude-plugins-official, contém `superpowers`), `ponytail` (DietrichGebert/ponytail), `claude-code-skills` (alirezarezvani/claude-skills, MIT: `pw`, `karpathy-coder`, `grill-me`).
- [ ] `enabledPlugins` com os 5; deny de `.env`; manter allow do template.
- [ ] `scripts/setup-claude.sh` idempotente: checa `claude`, instala os 5 com `--scope project`, roda `pre-commit install --hook-type pre-push`.
- [ ] `graphifyy==0.9.126` e `projectmem==0.3.7` (e `pre-commit==4.7.0`, `pytest`) no grupo dev; `graphify` instalado no projeto, `graphify-out/` gerado e versionado.
- [ ] `pjm init`; fundir o que ele escrever no `CLAUDE.md` dentro do `AGENTS.md`; ignorar `.projectmem/events.jsonl` e `.projectmem/watch.*`.
- [ ] `.mcp.json`: `agno-docs` (do template), `context7` (http), `projectmem` (`uv run python -m projectmem.mcp_server`, sem caminho absoluto).

### Tarefa 5: Segurança e CI

**Files:** `scripts/check-commit-identity.sh`, `scripts/scan-secrets.sh`, `tests/test_commit_identity.py`, `.pre-commit-config.yaml`, `.github/workflows/{ci,pr-lint,claude}.yml`, `.github/dependabot.yml`, `.github/pull_request_template.md`, `.github/ISSUE_TEMPLATE/{bug-report,feature-request,config}.yml`.

**Interfaces:**
- `scripts/check-commit-identity.sh [rev-list args...]` — sem argumentos usa `HEAD --not --remotes`; sai 1 listando cada commit com autor ≠ e-mail do gate ou committer ∉ {e-mail do gate, `noreply@github.com`}; sai 1 se não houver repo git.
- `scripts/scan-secrets.sh` — roda `gitleaks git --redact` nos commits ainda não enviados (mesma faixa).

- [ ] Teste `tests/test_commit_identity.py` (repo git temporário): `test_accepts_gate_identity`, `test_rejects_other_author_email`, `test_rejects_other_committer_email`, `test_accepts_github_web_committer`, `test_rejects_github_web_as_author`, `test_checks_unpushed_commits_on_new_branch`.
- [ ] Rodar → falha (script não existe); implementar; rodar → passa.
- [ ] `.pre-commit-config.yaml`: hook gitleaks (entry = `scripts/scan-secrets.sh`) e hook local de identidade, ambos `stages: [pre-push]`.
- [ ] `ci.yml`: jobs `validate` (validate.sh + pytest), `gitleaks`, `commit-identity` (faixa base..head do PR ou before..sha do push).
- [ ] `pr-lint.yml` (feat/fix/docs/test/refactor/chore), `claude.yml` (restrito a OWNER/MEMBER/COLLABORATOR, sem modelo fixo).
- [ ] Verificar: push de teste com segredo falso é barrado; commit com outro e-mail é barrado; `actionlint` aceita os workflows.

### Tarefa 6: AGENTS.md e READMEs

**Files:** `AGENTS.md` (~120 linhas), `README.md`, `README.md` curto em cada pasta de primeiro nível.

- [ ] AGENTS.md na ordem do prompt: o que é · contexto · mapa de pastas · ferramentas · regras · como criar capacidade (agent-folder-architect, layout hermes) · verificação.
- [ ] README raiz no modo README da beautify-github-readme, só Markdown + um SVG determinístico; `audit_readme.py` roda.

### Tarefa 7: Verificação e PR

- [ ] Grep do diff por nomes internos e e-mails; `git log --format='%an <%ae> | %cn <%ce>'` só mostra o gate.
- [ ] Commit no branch `claude/project-thread-hhtj3w`, push, PR para `main` (criar `main` só com ok do dono).
- [ ] Relatório: executado / verificado / não testado / bloqueado, com evidência. Docker não existe neste container, então `/health` fica "não testado".
