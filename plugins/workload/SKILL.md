---
name: workload
description: "Use when a team asks to run a service or a worker in an environment's Kubernetes cluster, or to run a new version of one."
---

# Workload

> Instrução operacional versionável. Textos e exemplos não conferem permissões de execução.

## Propósito

Golden path for a workload: the agent proposes a kro `Workload` instance (kro.run/v1alpha1) and the RGD, installed in each environment cluster, creates the ServiceAccount, ConfigMap, Deployment and (with a port) Service with the security baseline already fixed. The instance becomes `ACTIVE` only when what it creates is ready: for a new version, when the Deployment has seen it and every replica runs the new image and is available.

## Contexto e fonte de verdade

- Contexto: Golden path of the ADAP agent (ADR-0002, ADR-0013). The agent reads this guide with describe_kind; the output guard (schema + platform/policies) applies to the instance, and the cluster rules apply to what kro creates.
- Fonte principal: assets/platform/rgd.yaml, versioned in this repository and installed in each environment cluster with kro (platform/workloads/README.md).

## Acionamento

- Use when a team asks to run a service or a worker in an environment's Kubernetes cluster, or to run a new version of one.

## Pré-condições

- kro, this RGD, the cluster rules and their bindings installed in each environment cluster, and the hub's Argo CD syncing workloads/<environment>/ to it (platform/workloads/README.md)

## Entradas e validação inicial

| Entrada | Obrigatória | Origem | Como validar |
|---|---|---|---|
| metadata.name | Sim | Requester's conversation or ticket | The service's name, usually its repository's name: lowercase letters, digits and -. Pattern: ^[a-z][a-z0-9-]{1,40}$. |
| spec.team | Sim | Requester's conversation or ticket | Owning team; equal to metadata.namespace, which is also the Kubernetes namespace. |
| spec.environment | Sim | Requester's conversation or ticket | Environment, the same as the proposal's. Values: dev, hml, prd. |
| spec.image | Sim | Requester's conversation or ticket | Image the CD pipeline published, with a version: <registry>/<repository>:<tag> (not latest) or @sha256:<digest>. Never guess it: ask. |
| spec.port | Não | Requester's conversation or ticket | Port the service listens on; leave it out for a worker, which gets no Service. |
| spec.replicas, spec.cpu, spec.memory | Não | Requester's conversation or ticket | Defaults: 2 replicas, 250m and 256Mi (requests equal limits). Change only when the requester asks. |
| spec.config | Não | Requester's conversation or ticket | Non-secret settings as environment variables (string to string). A password, key or connection string never goes here. |

## Sequência de execução

1. **Executar:** Understand the request and fill in the inputs; ask only for what is missing, and always for the image if it was not given
   - **Comprovar por:** Values confirmed with the requester in the conversation
2. **Executar:** For a new version, read the current instance with list_instances and propose the same file with the new image and every other value unchanged; cite the kept values as one choice with source "house standard" (this golden path), and the image as what the requester asked
   - **Comprovar por:** list_instances answer with the workload's current spec
3. **Executar:** Build the kro Workload instance (metadata.namespace = spec.team) and run validate_manifests until it passes
   - **Comprovar por:** validate_manifests answer with files
4. **Executar:** With explicit confirmation, run open_gitops_pr with a justification
   - **Comprovar por:** Draft PR URL (or a simulation, without credentials)

## Decisões condicionais

| Se | Então | Caso contrário |
|---|---|---|
| The requester has not confirmed the values | Show the plan and ask before opening the PR | Open the draft PR with the justification |
| The request asks for a new version and the catalog has no instance for that service and environment | Say so and propose a new workload only if the requester confirms | Change only spec.image in the existing instance |

## Limites operacionais

- Never apply anything to a cluster or cloud; only Argo CD applies after the merge.
- The security baseline is fixed in the RGD and checked by the cluster rules: non-root, read-only root filesystem, no privilege escalation, no capabilities, RuntimeDefault seccomp, requests and limits. It is not a choice.
- Secret values never go in spec.config, a chat or a pull request; they go straight to the secrets vault.
- The workload has no Azure identity yet (docs/debt.md D21): say so when the service needs one to reach a database or a queue.
- The image must run as a numeric non-root user (USER 10001 in its Dockerfile, for example) and write only to /tmp: the root filesystem is read-only and a named user cannot be checked as non-root.

## Ações sujeitas a aprovação

- Merging the PR in the GitOps repository (human)

## Entregáveis e aceite

| Artefato | Critério de aceite |
|---|---|
| workloads/<environment>/<team>/<name>.yaml | kro Workload instance that passes validate_manifests, delivered in a draft PR in the GitOps repository; the environment's Argo CD Application applies it after the merge. |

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
