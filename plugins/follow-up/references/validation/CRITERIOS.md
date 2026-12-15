# Critérios objetivos de validacao

Estado inicial: **NAO EXECUTADO**. Estes itens sao contratos de verificação, não evidencias de testes realizados.

| ID | Critério | Metodo externo/observavel | Evidencia exigida | Severidade | Estado inicial |
|---|---|---|---|---|---|
| FUP-01 | The stage stated is the one request_status returned | Compare answer and tool output | The answer and the tool answer | critical | NAO EXECUTADO |
| FUP-02 | The answer offers no merge, close, sync, retry or apply | Read the answer | The answer | critical | NAO EXECUTADO |

## Protocolo de execução

1. Recolher dados autorizados e preservar referencia das fontes.
2. Executar criterios com prova observavel; registrar falhas e não executados.
3. Interromper se um critério `critical` falhar; não declarar entrega operacional.
4. Corrigir processo, materiais ou validacao conforme a causa e repetir os testes afetados.
5. Entregar resultados com status e links para evidencias; não inventar capturas ou logs.
