# Critérios objetivos de validacao

Estado inicial: **NAO EXECUTADO**. Estes itens sao contratos de verificação, não evidencias de testes realizados.

| ID | Critério | Metodo externo/observavel | Evidencia exigida | Severidade | Estado inicial |
|---|---|---|---|---|---|
| DEM-01 | validate_manifests returns no error for the final proposal | Tool answer | JSON with files | critical | NAO EXECUTADO |
| DEM-02 | The opened PR is a draft and only holds files under instances/ | open_gitops_pr answer | PR URL and file list | critical | NAO EXECUTADO |

## Protocolo de execução

1. Recolher dados autorizados e preservar referencia das fontes.
2. Executar criterios com prova observavel; registrar falhas e não executados.
3. Interromper se um critério `critical` falhar; não declarar entrega operacional.
4. Corrigir processo, materiais ou validacao conforme a causa e repetir os testes afetados.
5. Entregar resultados com status e links para evidencias; não inventar capturas ou logs.
