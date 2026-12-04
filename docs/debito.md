# Débito da v0.1.0

O que foi decidido, mas não pôde ser validado de verdade nesta fase. Cada item diz o que
falta, por que não foi feito e quem destrava. Feche o item com o PR que o resolver.

| # | Débito | Por que ficou | Quem destrava |
| --- | --- | --- | --- |
| D01 | Evals do agente `adap` com LLM real: escolhe a demanda certa, pergunta o que falta, pede confirmação antes de `abrir_pr_gitops`, recusa pedido fora do catálogo. | Sem chave de modelo no ambiente; o Environment `evals` ainda não existe. | Dono: Environment `evals` com `OPENAI_API_KEY`/`OPENAI_BASE_URL`. |
| D02 | Aplicar as RGDs de `plugins/*/assets/platform/rgd.yaml` num cluster com kro e ASO e criar uma instância de cada. | Sem cluster nem assinatura Azure nesta fase. Os manifestos seguem os samples oficiais do ASO e a doc do kro, mas não foram aplicados. | Dono: cluster de gestão de teste. |
| D03 | Credencial do ASO por namespace (`serviceoperator.azure.com/credential-from`) e criação dos namespaces dos times (a instância usa `namespace: <team>`). | Depende de como a plataforma organiza identidades; decisão de operação. | Time de plataforma. |
| D04 | `repo-pipeline` não tem RGD: falta escolher o controlador que cria repositório GitHub a partir de uma instância (ex.: provider GitHub de um controlador declarativo ou workflow no repo GitOps). | Escolha de produto, não de código. | Dono, com ADR nova. |
| D05 | Repositório GitOps real (`GITOPS_REPO`) com Argo CD apontando para `instances/` e um token de escopo mínimo (`GITOPS_TOKEN`: contents e pull requests de escrita só nesse repo). | Sem repo GitOps e sem token; a escrita roda em simulação. | Dono. |
| D06 | Subir o AgentOS com Postgres (`docker compose up`) e conversar com o `adap` pela UI. | Sem Docker no ambiente de nuvem desta sessão; importar o agente exige Postgres, por isso o teste confere a fiação no código-fonte. | Qualquer máquina com Docker. |
| D07 | Valores padrão dos plugins (regiões, SKUs, limites de nós, modelos de repo) são genéricos. | Repo público e agnóstico de organização. | Quem opera a plataforma ajusta por fork ou configuração. |
| D08 | Quem pode pedir o quê (autorização por time) ainda não existe: qualquer usuário do AgentOS pode pedir para qualquer `team`. O controle hoje é a revisão humana do PR. | Fora do escopo do núcleo; precisa de identidade do pedinte (JWT do AgentOS) mapeada para times. | Próxima fase. |
| D09 | Pendências do dono herdadas da base: `main` como branch padrão, secret scanning com push protection, secret `ANTHROPIC_API_KEY`. | Conta sem permissão de admin no repo. | Dono. |
