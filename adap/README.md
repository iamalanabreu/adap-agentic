# adap/

Núcleo do ADAP, sem dependência de Agno: demanda como dado e a única saída de escrita.

- **Entra:** `schemas.py` (tipos que o agente pode propor: CRDs oficiais do ASO fixados por sha256 e as RGDs dos caminhos dourados), `guard.py` (a trava: grupo permitido, schema sem campo desconhecido, políticas CEL de `platform/policies/`, caminho), `gitops.py` (confere e abre PR draft no repo GitOps, ou simula sem credencial) e `tools.py` (instruções e as cinco ferramentas do agente).
- **Não entra:** conhecimento de um recurso específico (vai num plugin), wiring do AgentOS (`app/`), segredos.
- **Por quê:** [ADR-0001](../docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md) e [ADR-0002](../docs/adr/0002-trava-por-politica-na-saida.md). Testes em `tests/test_guard.py`, `tests/test_gitops.py` e `tests/test_agent_tools.py`.
