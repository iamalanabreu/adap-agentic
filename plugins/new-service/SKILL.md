---
name: new-service
description: "Use when someone asks for a new service, API or worker, or for something that needs more than one component."
---

# New service

> Instrução operacional versionável. Textos e exemplos não conferem permissões de execução.

## Propósito

A new service is delivered whole: its repository and pipelines, the workload, its identity, its publication in the gateway and what it depends on (data, messaging). This guide says how ADAP delivers each part today and what it says about the parts it cannot deliver yet.

## Contexto e fonte de verdade

- Contexto: Capability guide of the ADAP agent (ADR-0011). The agent reads it with read_guide when a request matches the description; the output guard (schema + platform/policies) applies the same way to every manifest.
- Fonte principal: The platform ecosystem (list_components) for the parts of a service and whether ADAP delivers each one today; the GitOps repository (list_instances) for what already exists.

## Acionamento

- Use when someone asks for a new service, API or worker, or for something that needs more than one component.

## Pré-condições

- The ecosystem map answers (list_components) and the catalog can be read (list_instances)

## Entradas e validação inicial

| Entrada | Obrigatória | Origem | Como validar |
|---|---|---|---|
| Service name | Sim | Requester's conversation or ticket | Short lowercase name; it becomes the app part of every resource name (conventions in list_components). |
| Team | Sim | Requester's conversation or ticket | The requester's team, confirmed in the conversation; it is every manifest's metadata.namespace. |
| Environment | Sim | Requester's conversation or ticket | One of the environments in the conventions list_components returns. |
| Kind of service | Sim | Requester's conversation or ticket | Domain API, adapter or worker; it decides which parts apply (a worker is not published in the gateway). |
| What it depends on | Não | Requester's conversation or ticket | Database, cache, topic or queue the service uses, if any. |

## Sequência de execução

1. **Executar:** Call list_components for service and for each part it needs, to get the whole delivery: repository and pipelines, workload, identity, gateway publication, data and messaging.
   - **Comprovar por:** list_components answers
2. **Executar:** Call list_instances for the team, to see what the team already has and what waits for approval. Then call it with no team, to see what is shared with every requester: a team filter hides what another team shares.
   - **Comprovar por:** list_instances answers
3. **Executar:** Tell the requester the whole delivery, part by part. You deliver the parts the map marks adap. When the map marks a part not-yet, say plainly that ADAP cannot deliver it yet, what it takes, that it is done by hand for now and that the requester can do it themselves. Never name a team as the one who delivers it and never offer to pass the request on.
   - **Comprovar por:** The answer names every part and its state
4. **Executar:** Ask only for what is missing: for the parts you deliver (names, environment, sizes) and for what the parts not delivered yet will need (repository name, kind of service), so the list is complete.
   - **Comprovar por:** Values confirmed with the requester in the conversation
5. **Executar:** Build the manifests of the parts you deliver from the schema and the policies, as for any request, and run validate_manifests until it passes.
   - **Comprovar por:** validate_manifests answer with files
6. **Executar:** With explicit confirmation, run open_gitops_pr. In the review points, name every part of the service that is not in the pull request and why, so the reviewer sees the whole delivery.
   - **Comprovar por:** Draft PR URL (or a simulation, without credentials)

## Decisões condicionais

| Se | Então | Caso contrário |
|---|---|---|
| The service publishes an API | It goes into the gateway that already exists: propose the API (and its backend or product) pointing at the gateway by the azure_id that list_instances gives for the shared gateway. Never propose another gateway. | Leave the gateway parts out. |
| A manifest must point at something shared and list_instances gives no azure_id for it | Ask the requester for its Azure resource id, once. Never ask for the id of a resource in the team's own namespace; point at that one by name. | Use the azure_id from list_instances and do not ask. |
| The request does not need to point at anything shared | Do not hold it back and do not ask for an Azure resource id. | Follow the two decisions above. |
| The map marks a part never (a secret value) | Say it never goes through a chat or a pull request and is written straight to the vault; prefer a managed identity with a role assignment, which needs no secret. | Treat the part as the map marks it: adap or not-yet. |

## Limites operacionais

- A new service is delivered whole: never answer only for the cloud resources and never end at "that is not ADAP".
- Today ADAP delivers the service's identity, its publication in the gateway, data and messaging. The repository, the pipelines and the workload's Kubernetes objects (Deployment, Service, Ingress) are not delivered yet.
- What ADAP cannot deliver yet is never in the pull request: no Deployment, Service, Ingress, namespace, repository or pipeline manifest, and no improvised request for them.
- What already exists and is shared (the gateway, the cluster, the registry) is referenced, never created again.
- Never apply anything to a cluster or cloud; only Argo CD applies after the merge.

## Ações sujeitas a aprovação

- Merging the PR in the GitOps repository, on GitHub

## Entregáveis e aceite

| Artefato | Critério de aceite |
|---|---|
| Answer to the requester | Every part of the service is named, each one as delivered now or not yet, with what the parts not delivered yet take. |
| Manifests under instances/<team>/ in a draft pull request | Only parts the map marks adap; they pass validate_manifests; the review points name every part that is not in the pull request. |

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

## Portable resource manifest

- [examples/LEIA-ME.md](examples/LEIA-ME.md)
- [references/files/INDICE.md](references/files/INDICE.md)
- [references/notes.md](references/notes.md)
- [references/pending.md](references/pending.md)
- [references/validation/CRITERIOS.md](references/validation/CRITERIOS.md)
