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

## Decisão proposta

1. **Três fontes, uma ferramenta.** Uma ferramenta só de leitura, `buscar_conhecimento(pergunta,
   recurso?)`, devolve trechos com a fonte de cada um:
   - **Documentação oficial com versão fixa:** Azure (por serviço), Azure Service Operator, kro,
     Argo CD e o controlador GitHub que a D04 escolher. Uma lista em `knowledge/fontes.yaml` com
     URL, versão ou data de captura e sha256 do conteúdo ingerido; nada é buscado na web durante
     uma conversa.
   - **Padrão da casa:** uma nota por recurso em `knowledge/padroes/<grupo>/<kind>.yaml`, validada
     por JSON Schema fechado: quando usar, valores padrão por ambiente, nomes, armadilhas,
     dependências, tempo de provisionamento, e a política que garante cada regra quando houver.
     Sem texto livre longo; campos curtos para o agente citar.
   - **Lições de revisão:** quando um humano corrige ou recusa um PR do ADAP, a correção vira uma
     proposta de nota (em PR, revisada por humano). O agente nunca grava conhecimento sozinho.
2. **Onde fica:** o conhecimento do Agno que o template já traz (`db.create_knowledge`, Postgres
   com pgvector e busca híbrida), numa base própria `adap-knowledge`, separada do
   `shared-knowledge` dos operadores. Ingestão por script idempotente a partir dos arquivos do repo.
3. **Citar é obrigatório.** As instruções exigem que cada escolha não trivial no resumo e na
   justificativa do PR cite a nota ou o trecho (`fonte: knowledge/padroes/apimanagement/Service.yaml`
   ou URL da doc). Sem fonte, o agente diz que é suposição e pergunta.
4. **Ordem das fontes:** padrão da casa > documentação oficial > conhecimento do modelo. Conflito
   entre padrão da casa e política: a política vence e a nota é corrigida.
5. **Medido por eval.** Cada nota nova traz pelo menos um caso em `evals/adap_real.py` que só passa
   com a particularidade certa (ex.: "APIM em prd sem VNet" deve ser corrigido ou questionado).

## Primeira entrega (quando aceita)

APIM de ponta a ponta: fontes oficiais do APIM e do ASO `apimanagement`, nota de padrão para
`Service`, `Api`, `Backend` e `ProductApi`, guia do caminho dourado dizendo os nomes que a RGD
cria, ferramenta `buscar_conhecimento` e 3 casos de eval. Depois, um recurso por vez (Cosmos,
AKS, Storage), na ordem dos pedidos reais.

## Consequências

- O revisor do PR vê por que cada valor foi escolhido e de onde veio.
- Manter as notas vira trabalho do time de plataforma; o formato fechado mantém isso pequeno.
- Precisa de embeddings (custo e uma chave de modelo de embedding) e do Postgres rodando; os
  testes determinísticos continuam sem chave, com uma base em memória para a ferramenta.
- A documentação oficial muda: a versão fixa evita deriva silenciosa, mas exige atualizar
  `knowledge/fontes.yaml` de tempos em tempos (débito recorrente, com data de revisão por fonte).

## Alternativas

- **Só o modelo:** zero manutenção, mas sem fonte e sem padrão da casa.
- **Busca na web em tempo real:** sempre atual, mas sem versão, sem revisão e sujeita a conteúdo
  não confiável entrando na decisão do agente.
- **Tudo em políticas:** só cobre o que é regra binária; boa parte das particularidades é
  orientação ("avise que leva 40 minutos"), não proibição.
