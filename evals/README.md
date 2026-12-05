# evals/

Avaliações de comportamento dos agentes com o eval do Agno.

- **Entra:** casos em `cases.py` (`criteria`, `expected_tool_calls`) e o CLI `python -m evals`; `adap_real.py`, cenários do agente `adap` contra qualquer API compatível com OpenAI, sem Postgres (`ADAP_EVAL_API_KEY`, `ADAP_EVAL_BASE_URL`, `ADAP_EVAL_MODEL`; `python -m evals.adap_real`).
- **Não entra:** testes determinísticos (`tests/`). Evals gastam chamadas de modelo e só rodam com chave real, fora dos PRs.
- **Como:** skill [create-evals](../.agents/skills/create-evals/SKILL.md).
