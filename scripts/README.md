# scripts/

Setup, validation and security commands. Always run from the repo root.

- `setup-claude.sh`: prepares a fresh clone (venv, plugins, git hooks, graph).
- `venv_setup.sh`, `format.sh`, `validate.sh`, `generate_requirements.sh`: Python environment and quality gate (from the template).
- `check-commit-identity.sh`, `scan-secrets.sh`: pre-push gates (commit identity and gitleaks).
- `mcp_check.sh`, `entrypoint.sh`, `aws.py`: AgentOS MCP, container and deploy (from the template).
- **Out:** scripts with embedded secrets or absolute machine paths.
