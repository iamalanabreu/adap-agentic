# ADR-0003: base de conhecimento com citação

- **Status:** proposta (2026-12-06), aguardando revisão do dono; nenhum código antes do aceite
- **Relaciona:** [ADR-0001](0001-agente-livre-por-dentro-travado-na-saida.md) (livre por dentro) e
  [ADR-0002](0002-trava-por-politica-na-saida.md) (trava por política na saída)

## Contexto

A trava da ADR-0002 pega erro de **estrutura** (schema oficial) e de **regra** (políticas CEL).
Ela não pega erro de **particularidade**: um APIM que leva 30 a 45 minutos para provisionar, o
modo de VNet que muda a topologia, limites dos SKUs v2, nomes únicos no mundo, dependências entre
recursos (Api precisa do Service; Cosmos com `disableLocalAuth` exige identidade na aplicação).
Hoje o agente decide isso com o que o modelo aprendeu no treino (sem fonte, possivelmente
desatualizado), com as descrições dos campos dos CRDs e com os guias dos caminhos dourados.

A primeira rodada real com o pedido "nova API com repo, APIM e Cosmos" mostrou o efeito: o agente
não sabia o nome do serviço criado pelo caminho dourado do APIM e preferiu adiar a `Api`.

## Premissa: a demanda é aleatória

Não dá para prever quais dos milhares de recursos vão ser pedidos, nem escrever conhecimento para
todos antes. Por isso a proposta **não depende de conhecimento escrito antes do pedido**. Ela tem
um piso que vale para qualquer recurso e uma camada que cresce só com o que aparece de verdade.

## Decisão proposta

1. **Piso para qualquer recurso (nada escrito antes):**
   - **Schema oficial e políticas transversais** (ADR-0002). As regras de segurança são escritas
     por característica, não por recurso: valem para todo `*.azure.com` que tenha o campo
     (`publicNetworkAccess` desligado, TLS mínimo, identidade gerenciada em vez de chave local,
     tags, região). Um recurso nunca pedido antes já nasce coberto por elas.
   - **Documentação oficial buscada na hora.** Uma ferramenta só de leitura,
     `ler_documentacao(recurso)`, busca a página do serviço e a do CRD só em domínios oficiais
     numa lista fixa (Microsoft Learn, docs do ASO, kro, Argo CD), guarda em cache com data e
     sha256 e devolve o trecho com a URL. Nada fora da lista; o conteúdo é tratado como dado,
     nunca como instrução.
2. **Grau de confiança declarado no PR.** Cada escolha não trivial no resumo e na justificativa
   do PR leva a origem: `padrão da casa`, `documentação oficial (URL, data)` ou `suposição`.
   Quando um recurso não tem padrão da casa, o PR recebe o rótulo `adap/sem-padrao` e uma lista
   "pontos para o revisor conferir", e o agente pergunta antes o que a documentação não decide.
3. **O padrão da casa nasce das demandas reais, não antes delas.** Uma nota por recurso em
   `knowledge/padroes/<grupo>/<kind>.yaml` (JSON Schema fechado, campos curtos). Ela só é
   escrita quando o recurso aparece: depois do merge de um PR `adap/sem-padrao`, o ADAP compara o
   que propôs com o que o humano aprovou e abre um PR com a nota sugerida (o que o revisor mudou,
   o que perguntou). Um humano revisa a nota; o agente nunca grava conhecimento sozinho.
   Como poucos recursos concentram a maior parte dos pedidos, as notas cobrem o que importa
   depressa sem tentar cobrir tudo.
4. **Onde fica:** o conhecimento do Agno que o template já traz (`db.create_knowledge`, Postgres
   com pgvector e busca híbrida), numa base `adap-knowledge` separada do `shared-knowledge`,
   alimentada pelas notas do repo e pelo cache da documentação. `buscar_conhecimento` consulta
   as duas.
5. **Ordem das fontes:** política > padrão da casa > documentação oficial > conhecimento do
   modelo. Sem fonte, o agente diz que é suposição e pergunta.
6. **Medido por eval:** a eval ganha casos de recurso **sem** nota (o agente precisa declarar
   `sem-padrao`, citar a documentação e não inventar) e, para cada nota nova, um caso que só passa
   com a particularidade certa.

## Primeira entrega (quando aceita)

O piso primeiro, porque vale para qualquer pedido: políticas transversais, `ler_documentacao`
com a lista de domínios, o grau de confiança e o rótulo `adap/sem-padrao` no PR, e casos de eval
com recursos sem nota. A primeira nota da casa é a do APIM, só porque ele já apareceu num pedido
real (nova API com repo, APIM e Cosmos); as próximas vêm dos PRs revisados.

## Consequências

- O revisor do PR vê por que cada valor foi escolhido e de onde veio.
- Ninguém precisa escrever conhecimento antes de um pedido; o custo de manter notas cresce só com os recursos realmente pedidos, e cada nota nasce de uma revisão humana.
- A busca na documentação oficial na hora depende da rede e de páginas que mudam; o cache com data e sha256 deixa claro no PR qual versão foi usada.
- Precisa de embeddings (custo e uma chave de modelo de embedding) e do Postgres rodando; os
  testes determinísticos continuam sem chave, com uma base em memória para a ferramenta.
- A documentação oficial muda: a versão fixa evita deriva silenciosa, mas exige atualizar
  `knowledge/fontes.yaml` de tempos em tempos (débito recorrente, com data de revisão por fonte).

## Alternativas

- **Só o modelo:** zero manutenção, mas sem fonte e sem padrão da casa.
- **Busca livre na web:** cobre tudo, mas sem lista de fontes, sem versão e sujeita a conteúdo
  não confiável; ficou só a busca em domínios oficiais, com cache e citação.
- **Escrever notas para todos os recursos antes:** impossível com demanda aleatória.
- **Tudo em políticas:** só cobre o que é regra binária; boa parte das particularidades é
  orientação ("avise que leva 40 minutos"), não proibição.
