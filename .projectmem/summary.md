# projectmem - adap-agentic

_Last updated: 2026-12-06_

## Project purpose
AgentOS: a self-improving agent platform

## Recent issues
- No issues logged yet.

## Decisions
- ADR-0001: agente livre por dentro (só leitura), travado na saída (abrir_pr_gitops abre PR draft; humano aprova; Argo aplica) [docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md]
- ADR-0002: trava por política na saída; agente propõe manifestos de qualquer CRD do ASO (v2.23.0 fixado por sha256), validados por schema oficial sem campo desconhecido e políticas CEL (ValidatingAdmissionPolicy); plugins são caminhos dourados opcionais [docs/adr/0002-trava-por-politica-na-saida.md]
- English everywhere from v0.2.0 (owner, 2026-12-06): tool names (list_kinds, describe_kind, list_policies, validate_manifests, open_gitops_pr), code, policies, plugins, docs, commits and PRs. The agent still answers each requester in their language. Generator boilerplate of vendored skills stays... [adap/tools.py]
- ADR-0003 floor (v0.2.0): policies by characteristic via annotation adap.io/when-schema-has; public endpoints need adap.io/public-network-exception with a reason; approved-regions accepts global; read_docs limited to Learn/ASO/kro/Argo CD with cache (date+sha256); open_gitops_pr requires choices... [adap/gitops.py]
- ADR-0004 proposed: contracts/ holds JSON Schemas (proposal: request as data + manifests + choices + review_points; standard: house notes in knowledge/standards/<group>/<kind>.yaml). open_gitops_pr takes request instead of justification. No per-resource or per-family templates. [adap/contracts.py]

## Notes
- Agno Skills (LocalSkills) expõe get_skill_script(execute=True): o agente adap não recebe skills=; lê SKILL.md via descrever_demanda
- Importar agents/adap.py exige Postgres (app.registry conecta no import); testes conferem a fiação por AST

## Key files
- `docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md`
- `adap/catalog.py`
- `/assets/demand.yaml`
- `SKILL.md`
- `agents/adap.py`
- `docs/adr/0002-trava-por-politica-na-saida.md`
- `adap/tools.py`
- `adap/gitops.py`
- `adap/contracts.py`

## Open questions
- None logged yet.
