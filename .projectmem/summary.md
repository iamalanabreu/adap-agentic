# projectmem - adap-agentic

_Last updated: 2026-12-04_

## Project purpose
AgentOS: a self-improving agent platform

## Recent issues
- No issues logged yet.

## Decisions
- Hooks: gitleaks e gate de identidade ficam no pre-push (pre-commit framework); o pre-commit do git é do projectmem.
- Skills de terceiros em .agents/skills/ ficam como vieram: fora do ruff e do mypy.
- CLAUDE.md é uma linha (@AGENTS.md); o guia original do template foi para docs/agno-template.md.

## Notes
- chore: importa o template agentos-docker (commit 0f29d2c)
- docs: plano de implementação da base
- feat: instala as skills obrigatórias e a beautify-github-readme
- docs: contexto do projeto gerado pela project-context-architect
- New feature: feat: plugins, MCP, graphify e projectmem no escopo do projeto [scripts/setup-claude.sh]
- New feature: feat: gitleaks e gate de identidade no pre-push, CI mínima e Claude no GitHub [scripts/check-commit-identity.sh]

## Key files
- `AGENTS.md`
- `CLAUDE.md`
- `compose.yaml`
- `scripts/generate_requirements.sh`
- `app/main.py`
- `scripts/entrypoint.sh`
- `app/sandbox.py`
- `.mcp.json`
- `scripts/aws.py`
- `db/url.py`
- `.agents/skills/deploy-platform/SKILL.md`
- `agents/engineers.py`
- `.agents/skills/create-agent/SKILL.md`
- `app/company.py`
- `compose.prod.yaml`
- `evals/__main__.py`
- `evals/cases.py`
- `.agents/skills/review-and-improve/SKILL.md`
- `app/__init__.py`
- `docs/scaling.md`

## Open questions
- None logged yet.
