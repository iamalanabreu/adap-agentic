"""
ADAP
====

IDP agêntico: livre por dentro (só ferramentas de leitura), travado na saída
(abrir_pr_gitops abre PR em rascunho; um humano aprova e o Argo CD aplica).
Decisão: docs/adr/0001-agente-livre-por-dentro-travado-na-saida.md.
"""

from agno.agent import Agent

from adap.tools import INSTRUCTIONS, TOOLS
from app.registry import shared_learning
from app.settings import default_model
from db import get_postgres_db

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
