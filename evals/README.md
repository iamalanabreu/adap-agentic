# evals/

Agent behavior evaluations with Agno's eval.

- **In:** cases in `cases.py` (`criteria`, `expected_tool_calls`) and the `python -m evals` CLI; `adap_real.py`, scenarios for the `adap` agent against any OpenAI-compatible API, without Postgres (`ADAP_EVAL_API_KEY`, `ADAP_EVAL_BASE_URL`, `ADAP_EVAL_MODEL`; `python -m evals.adap_real`).
- **Out:** deterministic tests (`tests/`). Evals spend model calls and only run with a real key, outside PRs.
- **How:** skill [create-evals](../.agents/skills/create-evals/SKILL.md).
