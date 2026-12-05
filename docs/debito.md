# Débito

O que foi decidido, mas não pôde ser validado de verdade nesta fase. Cada item diz o que
falta, por que não foi feito e quem destrava. Feche o item com o PR que o resolver.

| # | Débito | Por que ficou | Quem destrava |
| --- | --- | --- | --- |
| D01 | Evals com LLM real em CI, com mais casos e repetições. **Parcial (2026-12-05):** `python -m evals.adap_real` roda 5 cenários num gateway compatível com OpenAI (AKS com confirmação, dado faltando, Redis sem caminho dourado, região proibida, pedido para aplicar direto): 5/5 com `claude-sonnet-5-5` e 5/5 com `gpt-5.2`, uma rodada cada, escrita em simulação. | Sem Environment `evals` no GitHub; uma rodada não mede variância. | Dono: Environment `evals` com a chave. |
| D02 | Aplicar as RGDs de `plugins/*/assets/platform/rgd.yaml` num cluster com kro e ASO. **Parcial:** os templates de cada RGD passam no schema oficial do ASO v2.23.0 e nas políticas (`tests/test_guard.py`). | Sem cluster nem assinatura Azure. | Dono: cluster de gestão de teste. |
| D03 | Credencial do ASO por namespace (`serviceoperator.azure.com/credential-from`) e criação dos namespaces dos times (a instância usa `namespace: <team>`). | Depende de como a plataforma organiza identidades; decisão de operação. | Time de plataforma. |
| D04 | Repositório com pipeline saiu do ADAP até existir um controlador GitHub declarativo (ex.: provider GitHub de um controlador ou workflow no repo GitOps); quando existir, os CRDs dele entram no índice como os do ASO. | Escolha de produto, não de código. | Dono, com ADR nova. |
| D05 | Repositório GitOps real (`GITOPS_REPO`) com Argo CD apontando para `instances/` e um token de escopo mínimo (`GITOPS_TOKEN`: contents e pull requests de escrita só nesse repo). | Sem repo GitOps e sem token; a escrita roda em simulação. | Dono. |
| D06 | Subir o AgentOS com Postgres (`docker compose up`) e conversar com o `adap` pela UI. | Sem Docker no ambiente de nuvem desta sessão; importar o agente exige Postgres, por isso o teste confere a fiação no código-fonte. | Qualquer máquina com Docker. |
| D07 | Valores das políticas (regiões aprovadas, tags, TLS, AKS) são genéricos e poucos; faltam regras de custo e tamanho. | Repo público e agnóstico de organização. | Quem opera a plataforma ajusta `platform/policies/`. |
| D08 | Quem pode pedir o quê (autorização por time) ainda não existe: qualquer usuário do AgentOS pode pedir para qualquer `team`. O controle hoje é a revisão humana do PR. | Fora do escopo do núcleo; precisa de identidade do pedinte (JWT do AgentOS) mapeada para times. | Próxima fase. |
| D09 | Pendências do dono herdadas da base: `main` como branch padrão, secret scanning com push protection, secret `ANTHROPIC_API_KEY`. | Conta sem permissão de admin no repo. | Dono. |
| D10 | Instalar `platform/policies/` no cluster com o `ValidatingAdmissionPolicyBinding` de cada política, para a regra barrar de novo na aplicação. | Sem cluster. | Time de plataforma. |
| D11 | O schema do ASO deixa campos sem `additionalProperties: false`; a trava recusa campo desconhecido, mas não sabe quais combinações de campos o Azure aceita: erros de negócio só aparecem quando o ASO aplica. | Limite do schema público. | Observar no primeiro cluster (D02). |
