---
name: recurso-storage
description: "Usar quando um time pedir armazenamento de objetos ou arquivos na Azure (Storage Account), em qualquer ambiente."
---

# Storage Account

> Instrução operacional versionável. Textos e exemplos não conferem permissões de execução.

## Propósito

Estruturar o pedido de Storage Account e entregá-lo como instância kro num PR GitOps em rascunho; um humano aprova e o Argo CD aplica.

## Contexto e fonte de verdade

- Contexto: Capacidade (plugin) do agente ADAP. O agente lê este guia com descrever_demanda; a única escrita é abrir_pr_gitops.
- Fonte principal: assets/demand.yaml (schema) e assets/platform/rgd.yaml (padrões aplicados pela plataforma), versionados neste repositório.

## Acionamento

- Usar quando um time pedir armazenamento de objetos ou arquivos na Azure (Storage Account), em qualquer ambiente.

## Pré-condições

- RGD instalada no cluster de gestão e ASO com credencial configurada pela plataforma

## Entradas e validação inicial

| Entrada | Obrigatória | Origem | Como validar |
|---|---|---|---|
| name | Sim | Conversa ou ticket de quem pediu | Nome global da conta: 3 a 24 minúsculas ou dígitos. Padrão: ^[a-z0-9]{3,24}$. |
| team | Sim | Conversa ou ticket de quem pediu | Time dono (vira o namespace da instância). Padrão: ^[a-z][a-z0-9-]{1,30}$. |
| environment | Sim | Conversa ou ticket de quem pediu | Ambiente. Valores: dev, hml, prd. |
| location | Sim | Conversa ou ticket de quem pediu | Regiões aprovadas pela plataforma. Valores: brazilsouth, eastus2. |
| redundancy | Sim | Conversa ou ticket de quem pediu | Redundância. prd usa ZRS. Valores: Standard_LRS, Standard_ZRS. |

## Sequência de execução

1. **Executar:** Entender o pedido e preencher as entradas; perguntar só o que faltar ou for ambíguo
   - **Comprovar por:** Valores confirmados com quem pediu na conversa
2. **Executar:** Rodar planejar_demanda e mostrar os arquivos gerados
   - **Comprovar por:** Resposta de planejar_demanda sem erro
3. **Executar:** Com confirmação explícita, rodar abrir_pr_gitops com justificativa
   - **Comprovar por:** URL do PR draft (ou simulação, sem credencial)

## Decisões condicionais

| Se | Então | Caso contrário |
|---|---|---|
| Quem pediu não confirmou os valores | Mostrar o plano e perguntar antes de abrir o PR | Abrir o PR draft com a justificativa |

## Limites operacionais

- Nunca aplicar nada em cluster ou nuvem; só o Argo CD aplica depois do merge.
- TLS 1.2 mínimo, só HTTPS e sem acesso público a blobs (fixos na RGD).
- Em prd, prefira Standard_ZRS; LRS em prd exige justificativa explícita de quem pediu.

## Ações sujeitas a aprovação

- Merge do PR no repositório GitOps (humano)

## Entregáveis e aceite

| Artefato | Critério de aceite |
|---|---|
| instances/recurso-storage/<environment>/<team>/<name>.yaml | Instância kro válida contra o schema da demanda, entregue num PR draft no repositório GitOps. |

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
- [assets/demand.yaml](assets/demand.yaml)
- [assets/instance.yaml](assets/instance.yaml)
- [assets/platform/rgd.yaml](assets/platform/rgd.yaml)

## Portable resource manifest

- [assets/demand.yaml](assets/demand.yaml)
- [assets/instance.yaml](assets/instance.yaml)
- [assets/platform/rgd.yaml](assets/platform/rgd.yaml)
- [examples/LEIA-ME.md](examples/LEIA-ME.md)
- [references/files/INDICE.md](references/files/INDICE.md)
- [references/notes.md](references/notes.md)
- [references/pending.md](references/pending.md)
- [references/validation/CRITERIOS.md](references/validation/CRITERIOS.md)
