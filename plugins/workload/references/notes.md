# Notas e aprendizado operacional

Estado inicial: **sem execuções e sem histórico comprovado de falhas**.

## Registros reais

Acrescentar registros apenas depois de um evento efetivamente observado:

- Data/hora de observacao e identificador da execução.
- Sintoma e evidência verificavel.
- Camada de causa: processo, caixa ou prova.
- Correcao versionada e responsavel pela aprovação, quando aplicavel.
- Evidencia de regressao/reexecucao e limitacoes.

Não armazenar dados sensiveis, segredos ou logs completos quando bastar referenciar local protegido.
