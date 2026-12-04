# projectmem - adap-agentic

_Last updated: 2026-12-04_

## Project purpose
AgentOS: a self-improving agent platform

## Recent issues
- No issues logged yet.

## Decisions
- ADR-0001: agente livre por dentro (só leitura), travado na saída (abrir_pr_gitops abre PR draft; humano aprova; Argo aplica) [docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md]
- Demanda como dado: plugins/<slug>/assets/demand.yaml com schema fechado (additionalProperties false, string só com enum ou pattern ancorado); saída é instância kro em instances/; RGD do plugin compõe ASO [adap/catalog.py]

## Notes
- Agno Skills (LocalSkills) expõe get_skill_script(execute=True): o agente adap não recebe skills=; lê SKILL.md via descrever_demanda
- Importar agents/adap.py exige Postgres (app.registry conecta no import); testes conferem a fiação por AST

## Key files
- `docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md`
- `adap/catalog.py`
- `/assets/demand.yaml`
- `SKILL.md`
- `agents/adap.py`

## Open questions
- None logged yet.
