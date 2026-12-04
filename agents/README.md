# agents/

Agentes Agno da aplicação, registrados em `app/main.py`.

- **Entra:** declaração de agentes (id estável, instruções, ferramentas, `default_model()`, DB compartilhado). O agente `adap` (`adap.py`) recebe só as ferramentas de `adap/tools.py`.
- **Não entra:** capacidades de domínio (cada uma vira um plugin em pasta própria, via agent-folder-architect), wiring do AgentOS (`app/`), segredos.
- **Como:** skills [create-agent](../.agents/skills/create-agent/SKILL.md) e [extend-agent](../.agents/skills/extend-agent/SKILL.md).
