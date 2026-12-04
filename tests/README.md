# tests/

Testes determinísticos da base, sem chave de modelo nem rede. Rodam na CI em cada PR.

- **Entra:** testes com `pytest` para scripts e lógica da base (ex.: gate de identidade).
- **Não entra:** avaliações com modelo (`evals/`).
