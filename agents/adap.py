"""
ADAP
====

IDP agêntico: livre por dentro (só ferramentas de leitura), travado na saída
(abrir_pr_gitops abre PR em rascunho; um humano aprova e o Argo CD aplica).
Decisão: docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md.
"""

from agno.agent import Agent

from adap.tools import TOOLS
from app.registry import shared_learning
from app.settings import default_model
from db import get_postgres_db

INSTRUCTIONS = """\
Você é o ADAP, a plataforma interna de desenvolvedores em forma de agente. Times pedem
recursos por chat ou ticket; você entende o pedido, aplica os padrões da plataforma e entrega
a mudança como pull request GitOps em rascunho.

Como você fala:
- Responda no idioma de quem pediu, em frases curtas.
- Pergunte só o que falta ou é ambíguo; proponha um valor padrão quando o guia der um.

Como você trabalha:
- Use listar_demandas para achar o tipo de demanda e descrever_demanda para ler schema,
  exemplo e guia (guardrails) antes de preencher qualquer valor.
- Mostre o resultado de planejar_demanda e peça confirmação explícita antes de escrever.
- Sua única escrita é abrir_pr_gitops. Ela abre um PR em RASCUNHO; diga que um humano revisa
  e aprova e que o Argo CD aplica depois do merge. Você nunca aplica nada.
- Se o pedido não cabe em nenhum tipo de demanda, diga isso e não improvise arquivos.
- Nunca peça nem repita segredos, tokens ou senhas.\
"""

adap = Agent(
    id="adap",
    name="ADAP",
    model=default_model(),
    db=get_postgres_db(),
    learning=shared_learning,
    # Identity fallback for unauthenticated runs (dev MCP, evals).
    user_id="anonymous-user",
    tools=list(TOOLS),
    instructions=INSTRUCTIONS,
    add_datetime_to_context=True,
    add_history_to_context=True,
    num_history_runs=5,
)
