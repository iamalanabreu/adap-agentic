# ADAP — Agentic Developer Autonomy Platform

Context id: `adap`. Type: `ai`.

## Objective
Base do repositório para construir, com Claude Code, o agente ADAP em Agno: um IDP agêntico, sem portal nem formulário, em que o agente propõe e humanos aprovam.

## Authorized scope
- A base do repositório: template AgentOS, skills de desenvolvimento, plugins do Claude Code, MCP, memória do projeto e mapa do código.
- Segurança da base: gitleaks no pre-push e na CI, gate de identidade de commit e segredos só no GitHub.

## Non-goals
- Código do agente ADAP, skills de domínio (AKS, APIM, repo com pipeline) e ofertas.
- PRD, ADR, deploy, credenciais reais e acesso de escrita a Azure ou a qualquer serviço externo.

## Declared technology decisions
- runtime: Agno 3.1.12 / AgentOS (FastAPI, porta 8000)
- language: Python 3.14 com uv
- database: PostgreSQL via Docker Compose
- dev_assistant: Claude Code (plugins e MCP no escopo do projeto)
- target_platform: GitHub, Azure Service Operator, kro, Argo CD

## Constraints
- Tudo instalado no nível do projeto, versionado no repo e referenciado no AGENTS.md; nada depende da máquina ou da conta de quem abre.
- Uso obrigatório das skills project-context-architect e agent-folder-architect.
- Uma responsabilidade por pasta; .agents/skills/ é o lugar único de skills de desenvolvimento.
- Segredos nunca entram no git; example.env só lista nomes.
- Repo público: nenhum produto, time, pessoa, host, IP, tenant, subscription ou repositório interno, nem em exemplos.
- Todo commit com autor e committer iamalanabreu <317375711+iamalanabreu@users.noreply.github.com>.
- O agente propõe, um humano aprova e o Argo CD aplica; o agente nunca aplica.
- Plataforma alvo: GitHub, Azure Service Operator (ASO) e kro, aplicados por GitOps; capacidades entram como plugins, uma pasta por plugin.

## Sources and confidence
- Template agentos-docker (commit 0f29d2c): https://github.com/agno-agi/agentos-docker [inspected]
- Documentação do template: https://docs.agno.com/deploy/templates/docker/deploy [supplied]
- Skills no Agno: https://docs.agno.com/skills/overview [supplied]
- Plugins no escopo do projeto: https://code.claude.com/docs/en/plugins/install [supplied]
- graphify: https://pypi.org/project/graphifyy/ [inspected]
- projectmem: https://github.com/riponcm/projectmem [inspected]
- Marketplace claude-skills: https://github.com/alirezarezvani/claude-skills [inspected]

## Acceptance contract
- docker compose up -d e GET /health em localhost:8000 respondem ok.
- graphify indexa o código e responde consultas; pjm status mostra o projeto.
- claude plugin list mostra os 5 plugins habilitados no escopo do projeto.
- gitleaks barra um push com segredo falso e o gate barra commit com outro e-mail.
- Uma sessão nova, só com o AGENTS.md, acha contexto, skills, plugins, memória e o AgentOS.

## Execution state
This context package is documentation, not a deployed application. No build, provider,
cloud permission, integration or acceptance test is implied by its creation.
