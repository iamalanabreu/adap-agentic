---
name: new-service
description: "Use when someone asks for a new service, API, worker or repository, or for something that needs more than one component."
---

# New service

> Instrução operacional versionável. Textos e exemplos não conferem permissões de execução.

## Propósito

A new service is delivered whole: its repository and pipelines, the workload, its identity, its publication in the gateway and what it depends on (data, messaging). This guide says how ADAP delivers each part today, how a repository travels in the same pull request, and what it says about the parts it cannot deliver yet.

## Contexto e fonte de verdade

- Contexto: Capability guide of the ADAP agent (ADR-0011). The agent reads it with read_guide when a request matches the description; the output guard (schema + platform/policies) applies the same way to every manifest.
- Fonte principal: The platform ecosystem (list_components) for the parts of a service and whether ADAP delivers each one today; the GitOps repository (list_instances) for what already exists; the organization's template repositories (read_template) for what a new repository starts from.

## Acionamento

- Use when someone asks for a new service, API, worker or repository, or for something that needs more than one component.

## Pré-condições

- The ecosystem map answers (list_components), the catalog can be read (list_instances) and the templates can be read (read_template)

## Entradas e validação inicial

| Entrada | Obrigatória | Origem | Como validar |
|---|---|---|---|
| Service name | Sim | Requester's conversation or ticket | Short lowercase name; it becomes the app part of every resource name (conventions in list_components). |
| Team | Sim | Requester's conversation or ticket | The requester's team, confirmed in the conversation; it is every manifest's metadata.namespace. |
| Environment | Não | Requester's conversation or ticket | One of the environments in the conventions list_components returns. A request for a repository alone has none. |
| Kind of service | Sim | Requester's conversation or ticket | Domain API, adapter or worker; it decides which parts apply (a worker is not published in the gateway) and which template the repository starts from. |
| What it depends on | Não | Requester's conversation or ticket | Database, cache, topic or queue the service uses, if any. |

## Sequência de execução

1. **Executar:** Call list_components for service and for each part it needs, to get the whole delivery: repository and pipelines, workload, identity, gateway publication, data and messaging.
   - **Comprovar por:** list_components answers
2. **Executar:** Call list_instances for the team, to see what the team already has and what waits for approval. Then call it with no team, to see what is shared with every requester: a team filter hides what another team shares.
   - **Comprovar por:** list_instances answers
3. **Executar:** Call read_template with no name to list the organization's templates, then read the one that fits the kind of service. Tell the requester what the new repository will contain, from its README and files: that is how its CI and CD pipelines arrive.
   - **Comprovar por:** read_template answers
4. **Executar:** Tell the requester the whole delivery, part by part. You deliver the parts the map marks adap. When the map marks a part not-yet, say plainly that ADAP cannot deliver it yet, what it takes, that it is done by hand for now and that the requester can do it themselves. Never name a team as the one who delivers it and never offer to pass the request on.
   - **Comprovar por:** The answer names every part and its state
5. **Executar:** Ask only for what is missing: the repository name, and for the cloud parts their names, environment and sizes. Ask for nothing a template or the map already answers.
   - **Comprovar por:** Values confirmed with the requester in the conversation
6. **Executar:** Build the manifests of the parts you deliver from the schema and the policies, as for any request. Add the repository to the same proposal as a RepositoryRequest (apiVersion adap.io/v1alpha1): metadata.name is the repository name, metadata.namespace the team, spec.template the template's name as read_template lists it and spec.description one line on what the service does. Run validate_manifests until it passes.
   - **Comprovar por:** validate_manifests answer with files
7. **Executar:** For the workload, read the workload guide with describe_kind (kro.run/v1alpha1 Workload) and add a Workload to the same proposal: metadata.name the service, metadata.namespace and spec.team the team, spec.environment the proposal's environment, spec.image the published image with its version (asked, never guessed), spec.port for an API and none for a worker.
   - **Comprovar por:** describe_kind answer and the Workload in validate_manifests
8. **Executar:** With explicit confirmation, run open_gitops_pr. Name the repository and its template in the choices (source platform ecosystem, component source-repository). In the review points, name every part of the service that is not in the pull request and why, so the reviewer sees the whole delivery.
   - **Comprovar por:** Draft PR URL (or a simulation, without credentials)

## Decisões condicionais

| Se | Então | Caso contrário |
|---|---|---|
| The request is only for a repository | Propose only the RepositoryRequest, with no environment and no cloud resource, after reading its template. | Deliver the whole service, part by part. |
| The requester names an image of the service that is already published (a registry path with a tag or a digest) and asks to run it | The service already has its repository and pipelines: follow the workload guide and propose only its Workload, adding nothing the requester did not ask for. | Deliver the whole service, part by part. |
| The service is new and no image of it is published yet (its repository and CD pipeline come with this pull request) | Leave the Workload out of this pull request, name it in the review points, and tell the requester to ask for it with the first image's version once the CD pipeline has published one. | Add the Workload with the image the requester gives. |
| The service publishes an API | It goes into the gateway that already exists: propose the API (and its backend or product) pointing at the gateway by the azure_id that list_instances gives for the shared gateway. Never propose another gateway. | Leave the gateway parts out. |
| A manifest must point at something shared and list_instances gives no azure_id for it | Ask the requester for its Azure resource id, once. Never ask for the id of a resource in the team's own namespace; point at that one by name. | Use the azure_id from list_instances and do not ask. |
| The request does not need to point at anything shared | Do not hold it back and do not ask for an Azure resource id. | Follow the two decisions above. |
| The map marks a part never (a secret value) | Say it never goes through a chat or a pull request and is written straight to the vault; prefer a managed identity with a role assignment, which needs no secret. | Treat the part as the map marks it: adap or not-yet. |

## Limites operacionais

- A new service is delivered whole: never answer only for the cloud resources and never end at "that is not ADAP".
- Today ADAP delivers the repository with its CI and CD pipelines (from the organization's template), the workload as a kro Workload (golden path workload), the service's identity, its publication in the gateway, data and messaging. Not yet: the workload's own Azure identity, ingress, autoscaling and the values of the new repository's GitHub environment that the CD pipeline signs in with; those are set by hand for now, and the answer says so.
- What ADAP cannot deliver yet is never in the pull request: the workload is only a Workload instance, never a raw Deployment, Service, Ingress or namespace manifest, and nothing is improvised for the rest.
- What already exists and is shared (the gateway, the cluster, the registry) is referenced, never created again.
- Never apply anything and never create a repository yourself: after the merge Argo CD applies the manifests and the platform's automation creates the repository.

## Ações sujeitas a aprovação

- Merging the PR in the GitOps repository, on GitHub

## Entregáveis e aceite

| Artefato | Critério de aceite |
|---|---|
| Answer to the requester | Every part of the service is named, each one as delivered now or not yet, with what the parts not delivered yet take. |
| Manifests under instances/<team>/ and the repository request under requests/repositories/<team>/ in a draft pull request | Only parts the map marks adap; they pass validate_manifests; the review points name every part that is not in the pull request. |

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
