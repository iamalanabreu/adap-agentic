# agents/

The application's Agno agents, registered in `app/main.py`.

- **In:** agent declarations (stable id, instructions, tools, `default_model()`, shared DB). The `adap` agent (`adap.py`) gets only the tools in `adap/tools.py`.
- **Out:** domain capabilities (each becomes a plugin in its own folder, via agent-folder-architect), AgentOS wiring (`app/`), secrets.
- **How:** skills [create-agent](../.agents/skills/create-agent/SKILL.md) and [extend-agent](../.agents/skills/extend-agent/SKILL.md).
