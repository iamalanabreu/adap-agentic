# ADAP: porta de entrada para agentes de código

ADAP (Agentic Developer Autonomy Platform) é um IDP agêntico, sem portal nem formulário.
O agente ADAP, em Agno, recebe pedidos por chat ou ticket, raciocina com ferramentas só de
leitura e só escreve abrindo um PR GitOps em rascunho: um humano aprova e o Argo CD aplica.

**Fase atual: v0.2.0, trava por política.** O agente `adap` é livre por dentro e travado na
saída ([ADR-0001](docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md)): propõe manifestos de
qualquer recurso do ASO, conferidos contra o schema oficial e as políticas da plataforma
([ADR-0002](docs/adr/0002-trava-por-politica-na-saida.md)). O que não foi validado
está em [docs/debito.md](docs/debito.md). Deploy, credenciais reais e aplicar qualquer coisa em
nuvem estão fora: se um pedido exigir isso, pare e pergunte.

<!-- engineering-context:adap -->
Read [this authorized context](docs/context/adap/INDEX.md) when working in this project.

## Mapa de pastas (uma responsabilidade por pasta)

| Pasta ou arquivo | Responsabilidade |
| --- | --- |
| `AGENTS.md` | Esta porta de entrada. `CLAUDE.md` só aponta para cá. |
| `docs/context/adap/` | Objetivo, escopo, não-objetivos, limites de dados e fontes (gerado pela project-context-architect). |
| `docs/agno-template.md` | Como o AgentOS do template funciona: onde cada mudança entra, storage, sandboxes. |
| `docs/agno-template-readme.md` | Como subir, operar e fazer deploy do AgentOS (README original do template). |
| `docs/adr/` | Decisões de arquitetura (ADR). |
| `docs/debito.md` | Backlog do que foi decidido e ainda não validado. |
| `docs/superpowers/plans/` | Planos de implementação aprovados. |
| `adap/` | Núcleo: índice de tipos (CRDs do ASO), trava na saída, PR GitOps draft e ferramentas do agente. |
| `platform/` | Versão fixa dos CRDs do ASO e políticas CEL (`ValidatingAdmissionPolicy`) que valem para tudo. |
| `plugins/` | Caminhos dourados opcionais (guia + RGD do kro), gerados pela agent-folder-architect. |
| `app/` | Wiring do AgentOS: registro, interfaces, Company, modelos, sandbox. |
| `agents/` | Agentes Agno. `adap.py` é o agente ADAP. |
| `evals/` | Avaliações de comportamento dos agentes (gastam chamadas de modelo). |
| `db/` | Banco PostgreSQL compartilhado e adaptadores de conhecimento. |
| `scripts/` | Setup, validação, gates de segurança. |
| `tests/` | Testes determinísticos da base (sem chave de modelo). |
| `.agents/skills/` | Lugar único das skills de desenvolvimento. `.claude/skills` é link para cá. |
| `.claude/settings.json` | Marketplaces, plugins habilitados, permissões e hooks do Claude Code. |
| `.mcp.json` | Servidores MCP do projeto. |
| `graphify-out/` | Mapa do código (`GRAPH_REPORT.md`, `graph.json`), gerado por AST. |
| `.projectmem/` | Memória do projeto: resumo, mapa, plano, decisões e issues. |
| `.github/` | CI, lint de título de PR, `@claude`, templates, Dependabot. |

## Primeiro uso num clone novo

```sh
git config user.name iamalanabreu
git config user.email 317375711+iamalanabreu@users.noreply.github.com
./scripts/setup-claude.sh      # venv, plugins do projeto, git hooks e grafo
source .venv/bin/activate
```

Para subir o AgentOS: skill [setup-platform](.agents/skills/setup-platform/SKILL.md)
(`cp example.env .env`, preencha a chave, `docker compose up -d --build`, `/health` na porta 8000).

## Ferramentas e quando usar cada uma

| Ferramenta | Onde está | Use quando |
| --- | --- | --- |
| project-context-architect | `.agents/skills/` | Mudar escopo, limites ou fontes: edite `docs/context/adap/context.json` e rode `adopt-plan` → revisar → `adopt-apply`. |
| agent-folder-architect | `.agents/skills/` | Criar ou evoluir uma capacidade (plugin) do agente. Veja a seção abaixo. |
| Skills do template | `.agents/skills/{setup-platform,create-agent,extend-agent,create-evals,improve,review-and-improve,deploy-platform}` | Subir o ambiente, criar ou mudar agentes Agno, evals, revisão e deploy. |
| beautify-github-readme | `.agents/skills/` (upstream fixo em `UPSTREAM.md`) | Escrever ou revisar READMEs: Markdown + SVG determinístico, sem imagem gerada. |
| graphify | `.agents/skills/graphify/`, `graphify-out/` | Antes de procurar no código (regras abaixo). |
| projectmem | `.projectmem/`, MCP `projectmem` | Memória entre sessões: decisões, tentativas que falharam, issues. |
| superpowers | plugin | Processo: brainstorm, plano, TDD, depuração, revisão antes de concluir. |
| ponytail | plugin | Menor mudança completa; nada de abstração que ninguém pediu. |
| grill-me | plugin | Interrogar um plano ramo a ramo antes de executar. |
| karpathy-coder | plugin | Revisar disciplina de código (simplicidade, diff cirúrgico). |
| pw | plugin | Testes com Playwright, quando houver interface. |
| Context7 e agno-docs | MCP | Documentação atual do Agno e das bibliotecas antes de afirmar uma API. |

## graphify

O grafo do código fica em `graphify-out/` e é reconstruído por hook de git após cada commit.

- Rode `graphify query "<pergunta>"` antes do primeiro grep ou leitura de código; use
  `graphify path "<A>" "<B>"` para relações e `graphify explain "<conceito>"` para um nó.
- Leia `graphify-out/GRAPH_REPORT.md` só para visão geral de arquitetura.
- Depois de mudar código, `graphify update .` (só AST, sem chave). Diff grande em
  `graph.json` num PR é esperado.

<!-- >>> projectmem bridge >>> -->
## projectmem

O projeto está registrado como **adap-agentic** (passe `project="adap-agentic"` nas ferramentas).

- Início de sessão: `start_session()` uma vez, antes de responder sobre o projeto.
- Antes de mudar um arquivo: `precheck_file(file_path)` mostra tentativas que já falharam.
- Durante o trabalho, use as ferramentas MCP e nunca edite `.projectmem/` à mão:
  `log_issue`, `record_attempt`, `record_fix` (com o id da issue), `add_decision`
  (com `supersedes=` quando substituir outra) e `add_note`.
<!-- <<< projectmem bridge <<< -->

## Regras

1. Tudo no nível do projeto, versionado e citado aqui. Nada depende da máquina de quem abre.
2. Uso obrigatório da project-context-architect (contexto) e da agent-folder-architect (capacidades).
3. Uma responsabilidade por pasta. Skills de desenvolvimento só em `.agents/skills/`.
4. Repo público: nenhum produto, time, pessoa, host, IP, tenant, subscription ou repo interno,
   nem em exemplos. Use nomes genéricos (`exemplo-app`, `minha-org`).
5. Segredos nunca entram no git. `example.env` só tem nomes; o `.env` real é ignorado e a
   leitura dele é negada ao Claude. No GitHub, chaves ficam em Secrets.
6. **Gate de identidade:** todo commit com autor E committer
   `iamalanabreu <317375711+iamalanabreu@users.noreply.github.com>`. Confira com
   `git var GIT_AUTHOR_IDENT` e `git var GIT_COMMITTER_IDENT`. Se divergir, pare.
7. TDD para lógica nova (superpowers:test-driven-development) e menor mudança completa (ponytail).
8. O agente propõe, um humano aprova, o Argo CD aplica. Plataforma alvo: GitHub, Azure Service
   Operator (ASO) e kro.
9. Dúvida sobre o AgentOS: [docs/agno-template.md](docs/agno-template.md) e a versão fixa do
   Agno em `pyproject.toml`. Não contorne recusas do framework.

## Como ampliar o que o ADAP atende

- **Recurso do ASO:** já está disponível. Para tipos de uma versão nova do ASO, atualize url e sha256 em `platform/crds.lock.json`.
- **Guardrail novo:** uma regra CEL em `platform/policies/` (formato `ValidatingAdmissionPolicy`), com caso que passa e caso que falha em `tests/test_guard.py`. O time de plataforma instala a mesma regra no cluster.
- **Caminho dourado:** uma pasta em `plugins/` gerada pela agent-folder-architect (layout `hermes`) com `SKILL.md` e a RGD. Passo a passo em [plugins/README.md](plugins/README.md). O agente lê o guia pela ferramenta `descrever_tipo`, não pelo `LocalSkills` do Agno, que pode executar scripts.

Ignore `${HERMES_SKILL_DIR}` nas skills: rode os scripts pelo caminho do repo.

## Como verificar

```sh
./scripts/validate.sh                              # ruff format, ruff check, mypy (igual à CI)
python -m adap.schemas                             # baixa os CRDs do ASO fixados (teste contra o schema real)
pytest -q tests                                    # trava, PR GitOps, ferramentas e gates da base
pre-commit run --hook-stage pre-push --all-files   # gitleaks + identidade, como no push
python3 .agents/skills/project-context-architect/scripts/context.py validate \
  --spec docs/context/adap/context.json --root .
git diff --check
```

A CI (`.github/workflows/ci.yml`) roda validate, pytest, gitleaks e commit-identity em cada
PR. Os testes não usam chave de modelo; evals com modelo real ficam no Environment `evals`.
Separe sempre o que foi executado, verificado, não testado ou bloqueado.
