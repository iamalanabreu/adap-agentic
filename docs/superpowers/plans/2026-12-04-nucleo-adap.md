# Plano: núcleo do ADAP em Agno (v0.1.0)

Decisão de arquitetura: [ADR-0001](../../adr/0001-agente-livre-por-dentro-travado-na-saida.md).
Execução ininterrupta pedida pelo dono; o que não puder ser validado vai para
[docs/debito.md](../../debito.md).

## Fase 0: decisão e contexto
- ADR-0001 e este plano.
- Contexto atualizado pela project-context-architect (escopo agora inclui o núcleo).

## Fase 1: demanda como dado (`adap/catalog.py`)
- Carrega `plugins/*/assets/demand.yaml`.
- Recusa schema aberto: `additionalProperties: false` e toda string com `enum` ou `pattern`
  (impede injeção de YAML pelos valores).
- `plan(demanda, entradas)`: valida com jsonschema, renderiza templates (`string.Template`),
  confere caminho relativo sem `..` e YAML válido. Testes primeiro.

## Fase 2: saída travada (`adap/gitops.py`)
- `open_draft_pr(plano)`: um commit via Git Data API (árvore, commit, ref) e PR `draft: true`.
- Sem `GITOPS_REPO`/`GITOPS_TOKEN`: simulação, nada é gravado.
- Testes com `httpx.MockTransport`: entrada inválida nunca chega ao HTTP; PR sempre draft.

## Fase 3: agente (`adap/tools.py`, `agents/adap.py`, `app/main.py`)
- Ferramentas de leitura: `listar_demandas`, `descrever_demanda`, `planejar_demanda`.
- Única escrita: `abrir_pr_gitops`.
- Agente `adap` registrado no AgentOS com memória compartilhada. Teste: conjunto de
  ferramentas exato, sem `get_skill_script`.

## Fase 4: plugins iniciais (agent-folder-architect, layout hermes)
- `recurso-storage` (recurso cloud), `cluster-aks`, `servico-apim`, `repo-pipeline`.
- Cada um: `SKILL.md`, `assets/demand.yaml`, template de instância kro e RGD com ASO.
- Teste de consistência: campos da RGD = propriedades do `demand.yaml`.

## Fase 5: fechamento
- Débito registrado, AGENTS.md e READMEs atualizados, grafo e projectmem.
- PR verde, fast-forward na main, tag `v0.1.0`.
