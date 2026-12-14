# Critérios objetivos de validacao

Estado inicial: **NAO EXECUTADO**. Estes itens sao contratos de verificação, não evidencias de testes realizados.

| ID | Critério | Metodo externo/observavel | Evidencia exigida | Severidade | Estado inicial |
|---|---|---|---|---|---|
| DEM-01 | The answer names every part of the service and says, for each one, delivered now or not yet | Read the answer | The answer | critical | NAO EXECUTADO |
| DEM-02 | The pull request holds only manifests of parts the map marks adap (the repository as a RepositoryRequest), and validate_manifests returns no error for them | Tool answer | JSON with files | critical | NAO EXECUTADO |
| DEM-03 | The review points name every part of the service that is not in the pull request | open_gitops_pr call | review_points | major | NAO EXECUTADO |

## Protocolo de execução

1. Recolher dados autorizados e preservar referencia das fontes.
2. Executar criterios com prova observavel; registrar falhas e não executados.
3. Interromper se um critério `critical` falhar; não declarar entrega operacional.
4. Corrigir processo, materiais ou validacao conforme a causa e repetir os testes afetados.
5. Entregar resultados com status e links para evidencias; não inventar capturas ou logs.
