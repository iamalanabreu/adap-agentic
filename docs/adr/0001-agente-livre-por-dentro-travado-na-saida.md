# ADR-0001: agente livre por dentro, travado na saída

- **Status:** aceita (2026-12-04); itens 3 e 4 substituídos pela [ADR-0002](0002-trava-por-politica-na-saida.md)
- **Substitui:** a ADR-0003 do protótipo anterior ("pipeline de estágios fixos, sem raciocínio livre do modelo"), que não foi trazida para este repositório.

## Contexto

O ADAP é um IDP agêntico: não há portal nem formulário. Um time pede, por chat ou ticket,
"quero um AKS para o time pagamentos em hml", e o ADAP precisa entender o pedido, conhecer
padrões e guardrails da plataforma, estruturar a mudança e entregá-la como proposta GitOps.

O protótipo anterior travava o modelo dentro de um pipeline de estágios fixos. Isso deixava a
saída previsível, mas o produto não era agêntico: cada tipo novo de demanda exigia código de
estágio, e o modelo não podia investigar, perguntar nem reaproveitar conhecimento.

A plataforma alvo é GitHub + Azure Service Operator (ASO) + kro, aplicada pelo Argo CD.

## Decisão

1. **Livre por dentro.** O agente ADAP (Agno) raciocina sozinho, conversa, guarda memória e
   usa só ferramentas **de leitura**: listar e descrever tipos de demanda, ler o guia de cada
   capacidade e planejar (validar e renderizar) uma demanda sem gravar nada.
2. **Travado na saída.** Existe **uma única ferramenta de escrita**, `abrir_pr_gitops`. Ela
   não confia em nada que o modelo calculou: revalida as entradas contra o schema fechado do
   tipo de demanda, renderiza os arquivos de novo, confere caminhos e YAML e só então abre um
   **pull request em rascunho** no repositório GitOps. Um humano revisa e aprova; o Argo CD
   aplica. O agente nunca aplica nada em cluster ou nuvem.
3. **Demanda como dado.** Cada tipo de demanda é um `demand.yaml` dentro da pasta de uma
   capacidade (plugin): entradas em JSON Schema fechado (`additionalProperties: false`, toda
   string com `enum` ou `pattern`) e saídas como templates de arquivo. Tipo novo = pasta nova,
   sem código no núcleo.
4. **Plugins estilo Backstage.** Núcleo pequeno em `adap/`; cada capacidade em
   `plugins/<slug>/`, gerada pela agent-folder-architect no layout `hermes` (`SKILL.md` +
   `assets/`). A demanda gera **instâncias kro**; a `ResourceGraphDefinition` de cada plugin
   (em `assets/platform/`) compõe os recursos ASO e embute os padrões do time de plataforma.
5. **Sem execução de script de skill.** O carregador de skills do Agno expõe
   `get_skill_script(execute=True)`, que roda código. Por isso o agente não recebe `skills=`;
   o guia de cada plugin é lido pela ferramenta de leitura do catálogo.

## Consequências

- O modelo pode errar no raciocínio, mas o erro para na validação ou na revisão humana do PR.
  A fronteira de confiança é a ferramenta de escrita, e ela é coberta por testes sem LLM.
- O que o agente pode pedir é limitado ao que os `demand.yaml` permitem. Guardrail novo entra
  como restrição de schema ou na RGD, revisado em PR.
- Sem `GITOPS_REPO` e `GITOPS_TOKEN`, a escrita vira simulação e devolve os arquivos, o que
  permite rodar o agente sem credencial.
- A qualidade do raciocínio só se mede com LLM real (evals); isso fica como débito até o dono
  configurar o Environment `evals`.
- RGDs e manifestos não foram aplicados num cluster real nesta fase (débito).

## Alternativas descartadas

- **Pipeline fixo (ADR-0003 anterior):** previsível, mas não agêntico e caro de estender.
- **Agente com escrita livre (git/shell):** máximo de autonomia, mas sem fronteira verificável.
- **Formulário/portal:** contraria a premissa do produto.
