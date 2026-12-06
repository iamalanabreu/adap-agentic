# agents/

The application's Agno agents, registered in `app/main.py`.

- **In:** agent declarations (stable id, instructions, tools, `default_model()`, shared DB). The `adap` agent lives in `adap/`: `create_adap()` builds it (AgentOS, evals and tests use the same factory) and `instructions.md` is its prompt. It gets only the tools in `adap/tools.py`, and the write pauses for a human approval ([ADR-0005](../docs/adr/0005-agent-structure.md)).
- **Out:** domain capabilities (each becomes a plugin in its own folder, via agent-folder-architect), AgentOS wiring (`app/`), secrets.
- **How:** skills [create-agent](../.agents/skills/create-agent/SKILL.md) and [extend-agent](../.agents/skills/extend-agent/SKILL.md).
