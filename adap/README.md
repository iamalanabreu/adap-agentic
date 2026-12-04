# adap/

Núcleo do ADAP, sem dependência de Agno: demanda como dado e a única saída de escrita.

- **Entra:** `catalog.py` (carrega `plugins/*/assets/demand.yaml`, exige schema fechado, valida e renderiza), `gitops.py` (revalida e abre PR draft no repo GitOps, ou simula sem credencial) e `tools.py` (as quatro ferramentas que o agente recebe).
- **Não entra:** conhecimento de um recurso específico (vai num plugin), wiring do AgentOS (`app/`), segredos.
- **Por quê:** [ADR-0001](../docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md). Testes em `tests/test_catalog.py`, `tests/test_gitops.py` e `tests/test_agent_tools.py`.
