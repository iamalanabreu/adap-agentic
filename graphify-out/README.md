# graphify-out/

Mapa do código gerado pelo [graphify](https://pypi.org/project/graphifyy/) a partir do AST, sem chave de API.

- **Entra:** `GRAPH_REPORT.md` e `graph.json`, reconstruídos pelo hook de git após cada commit (`graphify update .` à mão).
- **Não entra:** edição manual, cache local (`cache/`, `manifest.json`, `.graphify_*`, ignorados).
- **Uso:** `graphify query "<pergunta>"` antes de procurar no código.
