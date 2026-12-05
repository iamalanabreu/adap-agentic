<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="ADAP, um IDP agêntico: o pedido chega por chat ou ticket, o agente lê contexto só com ferramentas de leitura, abre um PR GitOps em rascunho, um humano aprova e o Argo CD aplica.">
</p>

**ADAP** (Agentic Developer Autonomy Platform) é um IDP agêntico. Em vez de portal e
formulário, o time pede o que precisa (um recurso de nuvem, um cluster AKS, uma API no APIM,
um repo com pipeline) por chat ou ticket. O agente conhece os padrões e guardrails da
plataforma, monta a mudança e abre um PR GitOps em rascunho. Uma pessoa aprova e o Argo CD aplica.

> [!NOTE]
> **v0.2.0: trava por política.** O agente `adap` propõe manifestos de qualquer recurso do
> Azure Service Operator (293 tipos na v2.23.0) ou de um caminho dourado do kro, e só escreve
> depois que eles passam no schema oficial e nas políticas da plataforma. Nada foi aplicado em
> nuvem real ainda; veja as decisões ([ADR-0001](docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md),
> [ADR-0002](docs/adr/0002-trava-por-politica-na-saida.md)) e o [débito](docs/debito.md).

## Como funciona

O agente é livre por dentro e travado na saída:

1. **Livre por dentro.** Um agente Agno, modular por domínio, raciocina e consulta contexto,
   padrões e o estado atual só com ferramentas de leitura.
2. **Travado na saída.** A única escrita é uma ferramenta que valida a mudança com regras fixas
   e abre um PR em rascunho. O agente propõe e nunca aplica.
3. **Humano no meio.** Alguém revisa e aprova o PR. O Argo CD aplica no cluster, com
   Azure Service Operator (ASO) e kro.

Não há um plugin por recurso: o schema de cada recurso vem dos CRDs oficiais do ASO e os
guardrails são regras CEL únicas em `platform/policies/`. Plugins são só caminhos dourados
opcionais (uma RGD do kro com guia) para pedidos frequentes.

## Primeira sessão

Precisa de `git`, [`uv`](https://docs.astral.sh/uv/), [Claude Code](https://code.claude.com)
e Docker.

```sh
git clone https://github.com/iamalanabreu/adap-agentic.git && cd adap-agentic
git config user.name iamalanabreu
git config user.email 317375711+iamalanabreu@users.noreply.github.com
./scripts/setup-claude.sh        # venv, plugins do projeto, git hooks e mapa do código
cp example.env .env              # preencha a chave do modelo (o .env nunca vai para o git)
docker compose up -d --build
curl -sSf http://localhost:8000/health
```

Depois abra o Claude Code na pasta. Ele entra pelo [`AGENTS.md`](AGENTS.md), que diz onde
está cada coisa, que ferramenta usar e como verificar o trabalho.

## O que vem na base

| Peça | Para quê |
| --- | --- |
| Agente `adap` ([`agents/adap.py`](agents/adap.py), [`adap/`](adap/README.md)) | Ferramentas de leitura e a única escrita: PR GitOps em rascunho |
| [`platform/`](platform/README.md) | CRDs do ASO fixados por sha256 e políticas CEL que valem para tudo |
| [`plugins/`](plugins/README.md) | Caminhos dourados opcionais: guia + RGD do kro |
| [agentos-docker](https://github.com/agno-agi/agentos-docker) | AgentOS (FastAPI, porta 8000) + PostgreSQL em Docker Compose |
| project-context-architect | Escopo, limites e fontes em [`docs/context/adap/`](docs/context/adap/INDEX.md) |
| agent-folder-architect | Gera as pastas de caminho dourado a partir de um blueprint |
| superpowers, ponytail, grill-me, karpathy-coder, pw | Plugins do Claude Code no escopo do projeto |
| graphify | Mapa do código para a IA, só AST, sem chave de API |
| projectmem | Memória do projeto entre sessões, versionada em `.projectmem/` |
| Context7 e agno-docs | Documentação atual por MCP |
| gitleaks + gate de identidade | Barram segredo e e-mail errado antes do push e de novo na CI |

## Verificar

```sh
./scripts/validate.sh                              # formato, lint e tipos
pytest -q tests                                    # testes determinísticos, sem chave de modelo
python -m adap.schemas                             # baixa os CRDs do ASO fixados (ativa o teste contra o schema real)
python -m evals.adap_real                          # cenários com LLM real (ADAP_EVAL_API_KEY, _BASE_URL, _MODEL)
pre-commit run --hook-stage pre-push --all-files   # gitleaks e identidade de commit
```

A CI roda o mesmo em cada PR. `@claude` num PR ou issue chama o Claude Code (só dono e
colaboradores). Chaves ficam em GitHub Secrets e nunca no repositório.

## Licença

[Apache-2.0](LICENSE), herdada do template do Agno. As skills de terceiros em
`.agents/skills/` mantêm as licenças delas.
