# evals/

Avaliações de comportamento dos agentes com o eval do Agno.

- **Entra:** casos em `cases.py` (`criteria`, `expected_tool_calls`) e o CLI `python -m evals`.
- **Não entra:** testes determinísticos (`tests/`). Evals gastam chamadas de modelo e só rodam com chave real, fora dos PRs.
- **Como:** skill [create-evals](../.agents/skills/create-evals/SKILL.md).
