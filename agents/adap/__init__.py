"""
ADAP
====

Agentic IDP: free inside (read-only tools), locked at the output (open_gitops_pr opens a draft
PR; a human approves and Argo CD applies). Structure: docs/adr/0005-agent-structure.md.

AgentOS (`app/main.py`) and the evals (`evals/adap_real.py`) build the agent with the same
factory, so what is evaluated is what runs.
"""

from pathlib import Path

from agno.agent import Agent
from agno.db.base import BaseDb
from agno.learn import LearningMachine
from agno.models.base import Model
from agno.tools import Toolkit

from adap.tools import TOOLS
from app.settings import adap_model

INSTRUCTIONS = (Path(__file__).parent / "instructions.md").read_text().strip()
WRITE = "open_gitops_pr"


def create_adap(*, db: BaseDb, model: Model | None = None, learning: LearningMachine | None = None) -> Agent:
    return Agent(
        id="adap",
        name="ADAP",
        model=model or adap_model(),
        db=db,
        learning=learning,
        # Identity fallback for unauthenticated runs (dev MCP, evals).
        user_id="anonymous-user",
        # The write pauses the run until a human approves the exact call (ADR-0005).
        tools=[Toolkit(name="adap", tools=list(TOOLS), requires_confirmation_tools=[WRITE])],
        tool_call_limit=40,
        instructions=INSTRUCTIONS,
        add_datetime_to_context=True,
        add_history_to_context=True,
        num_history_runs=5,
    )
