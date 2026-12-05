# tests/

Testes determinísticos, sem chave de modelo nem rede: trava na saída, PR GitOps, ferramentas do agente e gates da base. Rodam na CI em cada PR.

- **Entra:** testes com `pytest` para scripts e lógica da base (ex.: gate de identidade).
- **Não entra:** avaliações com modelo (`evals/`).
