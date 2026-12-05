---
name: servico-apim
description: "Usar quando um time pedir um gateway de APIs gerenciado (Azure API Management)."
---

# Serviço API Management

> Instrução operacional versionável. Textos e exemplos não conferem permissões de execução.

## Propósito

Caminho dourado para Serviço API Management: o agente propõe uma instância kro `ApimService` (kro.run/v1alpha1) e a RGD da plataforma cria os recursos ASO com os padrões já fixados.

## Contexto e fonte de verdade

- Contexto: Caminho dourado opcional do agente ADAP (ADR-0002). O agente lê este guia com descrever_tipo; a trava na saída (schema + platform/policies) vale do mesmo jeito para qualquer recurso.
- Fonte principal: assets/platform/rgd.yaml, versionado neste repositório e instalado no cluster pelo time de plataforma.

## Acionamento

- Usar quando um time pedir um gateway de APIs gerenciado (Azure API Management).

## Pré-condições

- RGD instalada no cluster de gestão e ASO com credencial configurada pela plataforma

## Entradas e validação inicial

| Entrada | Obrigatória | Origem | Como validar |
|---|---|---|---|
| metadata.name | Sim | Conversa ou ticket de quem pediu | Nome global do serviço. Padrão: ^[a-z][a-z0-9-]{2,40}$. |
| spec.team | Sim | Conversa ou ticket de quem pediu | Time dono (vira o namespace da instância). Padrão: ^[a-z][a-z0-9-]{1,30}$. |
| spec.environment | Sim | Conversa ou ticket de quem pediu | Ambiente. Valores: dev, hml, prd. |
| spec.location | Sim | Conversa ou ticket de quem pediu | Regiões aprovadas pela plataforma. Valores: brazilsouth, eastus2. |
| spec.sku | Sim | Conversa ou ticket de quem pediu | SKU v2 aprovado. Valores: BasicV2, StandardV2. |
| spec.publisherEmail | Sim | Conversa ou ticket de quem pediu | E-mail de contato do time (caixa do time, não de pessoa). Padrão: ^[a-z0-9._-]+@[a-z0-9.-]+\.[a-z]{2,}$. |

## Sequência de execução

1. **Executar:** Entender o pedido e preencher as entradas; perguntar só o que faltar ou for ambíguo
   - **Comprovar por:** Valores confirmados com quem pediu na conversa
2. **Executar:** Montar a instância kro ApimService (metadata.namespace = time) e rodar validar_manifestos até passar
   - **Comprovar por:** Resposta de validar_manifestos com arquivos
3. **Executar:** Com confirmação explícita, rodar abrir_pr_gitops com justificativa
   - **Comprovar por:** URL do PR draft (ou simulação, sem credencial)

## Decisões condicionais

| Se | Então | Caso contrário |
|---|---|---|
| Quem pediu não confirmou os valores | Mostrar o plano e perguntar antes de abrir o PR | Abrir o PR draft com a justificativa |

## Limites operacionais

- Nunca aplicar nada em cluster ou nuvem; só o Argo CD aplica depois do merge.
- Só SKUs v2; capacidade 1 (fixa na RGD).
- publisherEmail é a caixa do time, nunca o e-mail de uma pessoa.

## Ações sujeitas a aprovação

- Merge do PR no repositório GitOps (humano)

## Entregáveis e aceite

| Artefato | Critério de aceite |
|---|---|
| instances/<team>/kro.run/apimservice-<name>.yaml | Instância kro que passa em validar_manifestos, entregue num PR draft no repositório GitOps. |

## Prova e conclusão

Aplicar cada critério em [validacao/CRITERIOS.md](references/validation/CRITERIOS.md). Para cada verificação, reportar método, evidência e estado (aprovado, reprovado ou não executado). Não alegar sucesso sem verificação. Falha crítica impede concluir como operacional. Se diversas verificações falharem, revisar processo e fontes antes de corrigir apenas o output.

## Tratamento de falhas e evolução

Classificar: erro de processo (alterar SKILL.md), ferramenta/fonte (alterar arquivos, scripts, exemplos) ou prova (alterar criterios/testes). Documentar falhas reais, causa e revalidação em notas.md. Não alterar arquivos mestres ou executar ações externas sem autorização.

## Recursos

- [Índice de arquivos](references/files/INDICE.md)
- [Guia de exemplos](examples/LEIA-ME.md)
- [Critérios objetivos](references/validation/CRITERIOS.md)
- [Notas e aprendizado](references/notes.md)
- [Pendências e suposições](references/pending.md)
- [assets/platform/rgd.yaml](assets/platform/rgd.yaml)

## Portable resource manifest

- [assets/platform/rgd.yaml](assets/platform/rgd.yaml)
- [examples/LEIA-ME.md](examples/LEIA-ME.md)
- [references/files/INDICE.md](references/files/INDICE.md)
- [references/notes.md](references/notes.md)
- [references/pending.md](references/pending.md)
- [references/validation/CRITERIOS.md](references/validation/CRITERIOS.md)
