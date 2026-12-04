# app/

Wiring do AgentOS: o que liga agentes, banco, interfaces e Company.

- **Entra:** `main.py` (registro e OS Manager), `interfaces.py` (MCP, Slack), `company.py` e `config.yaml` (Products, prompts), `registry.py` (Studio), `settings.py` (modelos), `sandbox.py`.
- **Não entra:** lógica de agente (`agents/`), regras de domínio, valores de credenciais.
- **Referência:** [docs/agno-template.md](../docs/agno-template.md).
