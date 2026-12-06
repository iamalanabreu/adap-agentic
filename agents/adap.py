"""
ADAP
====

Agentic IDP: free inside (read-only tools), locked at the output
(open_gitops_pr opens a draft PR; a human approves and Argo CD applies).
Decision: docs/adr/0001-free-inside-locked-at-output.md.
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
