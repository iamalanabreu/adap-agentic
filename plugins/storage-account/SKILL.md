---
name: storage-account
description: "Use when a team asks for object or file storage on Azure (Storage Account), in any environment."
---

# Storage Account

> Instrução operacional versionável. Textos e exemplos não conferem permissões de execução.

## Propósito

Golden path for Storage Account: the agent proposes a kro `StorageAccountRequest` instance (kro.run/v1alpha1) and the platform RGD creates the ASO resources with the standards already fixed. The instance becomes `ACTIVE` only when what it creates is ready.

## Contexto e fonte de verdade

- Contexto: Optional golden path of the ADAP agent (ADR-0002). The agent reads this guide with describe_kind; the output guard (schema + platform/policies) applies the same way to any resource.
- Fonte principal: assets/platform/rgd.yaml, versioned in this repository and installed in the cluster with the platform.

## Acionamento

- Use when a team asks for object or file storage on Azure (Storage Account), in any environment.

## Pré-condições

- RGD installed in the management cluster and ASO with credentials configured by the platform

## Entradas e validação inicial

| Entrada | Obrigatória | Origem | Como validar |
|---|---|---|---|
| metadata.name | Sim | Requester's conversation or ticket | Globally unique account name: 3 to 24 lowercase letters or digits. Pattern: ^[a-z0-9]{3,24}$. |
| spec.team | Sim | Requester's conversation or ticket | Owning team (becomes the instance's namespace). Pattern: ^[a-z][a-z0-9-]{1,30}$. |
| spec.environment | Sim | Requester's conversation or ticket | Environment. Values: dev, hml, prd. |
| spec.location | Sim | Requester's conversation or ticket | Regions approved by the platform. Values: brazilsouth, eastus2. |
| spec.redundancy | Sim | Requester's conversation or ticket | Redundancy. prd uses ZRS. Values: Standard_LRS, Standard_ZRS. |

## Sequência de execução

1. **Executar:** Understand the request and fill in the inputs; ask only for what is missing or ambiguous
   - **Comprovar por:** Values confirmed with the requester in the conversation
2. **Executar:** Build the kro StorageAccountRequest instance (metadata.namespace = team) and run validate_manifests until it passes
   - **Comprovar por:** validate_manifests answer with files
3. **Executar:** With explicit confirmation, run open_gitops_pr with a justification
   - **Comprovar por:** Draft PR URL (or a simulation, without credentials)

## Decisões condicionais

| Se | Então | Caso contrário |
|---|---|---|
| The requester has not confirmed the values | Show the plan and ask before opening the PR | Open the draft PR with the justification |

## Limites operacionais

- Never apply anything to a cluster or cloud; only Argo CD applies after the merge.
- TLS 1.2 minimum, HTTPS only, no public blob access and no account keys (fixed in the RGD).
- In prd, prefer Standard_ZRS; LRS in prd needs an explicit justification from the requester.

## Ações sujeitas a aprovação

- Merging the PR in the GitOps repository (human)

## Entregáveis e aceite

| Artefato | Critério de aceite |
|---|---|
| instances/<team>/kro.run/storageaccountrequest-<name>.yaml | kro instance that passes validate_manifests, delivered in a draft PR in the GitOps repository. |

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
