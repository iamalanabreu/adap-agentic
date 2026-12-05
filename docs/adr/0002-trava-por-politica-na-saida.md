# ADR-0002: trava por política na saída, não catálogo de demandas

- **Status:** aceita (2026-12-05, escolha do dono)
- **Altera:** o item 3 (demanda como dado) e o item 4 (plugins) da [ADR-0001](0001-agente-livre-por-dentro-travado-na-saida.md). Os itens 1, 2 e 5 continuam.

## Contexto

A v0.1.0 trava o agente na **entrada**: cada tipo de demanda é um `demand.yaml` escrito à mão,
com schema fechado e template. Isso é seguro, mas não escala: existem milhares de recursos e
demandas, e cada um exigiria uma pasta mantida por alguém.

O Azure Service Operator já publica o schema OpenAPI de cada recurso que suporta (os CRDs), e
o kro gera um CRD para cada `ResourceGraphDefinition`. O schema de cada recurso já existe; não
precisamos reescrevê-lo.

## Decisão proposta

1. **O agente monta o manifesto.** Com ferramentas de leitura, ele lista os tipos disponíveis
   (CRDs do ASO e das RGDs instaladas), lê o schema do tipo e o conhecimento da plataforma, e
   propõe os objetos Kubernetes como dados estruturados (não texto).
2. **A trava fica na saída.** `abrir_pr_gitops` recebe a lista de objetos e, antes de qualquer
   chamada ao GitHub:
   - confere que o `apiVersion/kind` está na lista de grupos permitidos (ex.: `*.azure.com`, `kro.run`);
   - valida cada objeto contra o `openAPIV3Schema` do CRD daquela versão;
   - avalia as **políticas da plataforma**, escritas em CEL no formato do
     `ValidatingAdmissionPolicy` do Kubernetes (regiões aprovadas, tags obrigatórias, TLS mínimo,
     nada público, limites de tamanho);
   - serializa com `yaml.safe_dump` e grava só sob `instances/`.
   Qualquer violação volta como erro para o agente corrigir.
3. **Mesma política duas vezes.** As mesmas regras CEL são instaladas no cluster como
   `ValidatingAdmissionPolicy`, então o que escapar da ferramenta ainda é barrado na aplicação.
4. **Plugins viram caminhos dourados opcionais.** Uma RGD com guia continua útil para pedidos
   frequentes (ex.: "AKS padrão"), mas não é mais condição para o agente atender um pedido.

## Implementação (v0.2.0)

- `platform/crds.lock.json`: ASO v2.23.0, 293 CRDs, sha256 conferido no download (`python -m adap.schemas`).
- `adap/schemas.py` (índice de tipos), `adap/guard.py` (trava), `platform/policies/` (CEL).
- Ferramentas: `listar_tipos`, `descrever_tipo`, `listar_politicas`, `validar_manifestos` e a escrita `abrir_pr_gitops`.
- Os plugins ficam com `SKILL.md` e a RGD; `repo-pipeline` saiu até existir um controlador GitHub (débito D04).

## Consequências

- Recurso novo do ASO fica disponível sem código nem pasta nova; guardrail novo é uma regra CEL.
- A superfície que o agente pode propor cresce muito; a revisão humana do PR e as políticas
  passam a carregar mais peso. Políticas precisam de testes próprios (casos que devem passar e falhar).
- Precisamos versionar os CRDs usados na validação (cópia fixa por versão do ASO) para que a
  ferramenta e o cluster concordem.

## Alternativas

- **Catálogo curado (v0.1.0):** previsível, não escala.
- **`demand.yaml` gerado dos CRDs, um plugin por família:** escala melhor, mas ainda exige
  decidir campo a campo o que expor; a política continua necessária para os valores.
