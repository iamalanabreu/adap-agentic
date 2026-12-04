# scripts/

Comandos de setup, validação e segurança. Rode sempre da raiz do repo.

- `setup-claude.sh`: prepara um clone novo (venv, plugins, git hooks, grafo).
- `venv_setup.sh`, `format.sh`, `validate.sh`, `generate_requirements.sh`: ambiente Python e gate de qualidade (do template).
- `check-commit-identity.sh`, `scan-secrets.sh`: gates de pre-push (identidade de commit e gitleaks).
- `mcp_check.sh`, `entrypoint.sh`, `aws.py`: MCP do AgentOS, container e deploy (do template).
- **Não entra:** script com segredo embutido ou caminho absoluto de máquina.
