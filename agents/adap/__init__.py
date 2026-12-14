"""
ADAP
====

Agentic IDP: free inside (read-only tools), locked at the output (open_gitops_pr opens a draft
PR; a human approves and Argo CD applies). Structure: docs/adr/0005-agent-structure.md.

AgentOS (`app/main.py`) and the evals (`evals/adap_real.py`) build the agent with the same
factory, so what is evaluated is what runs.
"""

import json
from collections.abc import Callable
from os import getenv
from pathlib import Path
from typing import Any

from agno.agent import Agent
from agno.db.base import BaseDb
from agno.learn import LearningMachine
from agno.models.base import Model
from agno.run import RunContext
from agno.run.authorization import current_authorization
from agno.tools import Toolkit

from adap import guides, tools
from adap.authz import Requester
from app.settings import adap_model

# What is true for every request. What is about one kind of request lives in its guide (ADR-0011).
CORE = (Path(__file__).parent / "instructions.md").read_text().strip()


def instructions(entries: list[dict[str, str]]) -> str:
    """The core plus one line per capability guide: the agent reads a guide only when a request matches its line."""
    if not entries:
        return CORE
    return CORE + "\n\nGuides:\n" + "\n".join(f"- {e['name']}: {e['description']}" for e in entries)


INSTRUCTIONS = instructions(guides.index())
WRITE = "open_gitops_pr"
NO_IDENTITY = json.dumps(
    {"error": "this request has no verified identity and authorization is on: nothing is listed or written"}
)


def _requester(run_context: RunContext) -> Requester | None:
    """Who is asking, from the token AgentOS verified for this request (ADR-0007); None without one.

    The live request wins over the run's stored context: on a resumed run, the caller is who resumes it.
    """
    authority = current_authorization() or run_context.authorization
    if authority is None:
        return None
    claims = authority.context.claims
    teams = claims.get(getenv("ADAP_TEAMS_CLAIM", "teams"))
    return {
        "sub": str(authority.context.principal_id or "unknown"),
        "teams": [t for t in teams if isinstance(t, str)] if isinstance(teams, list) else [],
    }


def _tools(authorization: bool) -> list[Callable[..., str]]:
    """The domain tools, with the three that act for a team taking the requester from the run, not from the model."""

    def list_instances(run_context: RunContext, team_name: str = "", kind: str = "") -> str:
        requester = _requester(run_context)
        if authorization and requester is None:
            return NO_IDENTITY
        return tools.list_instances(team_name, kind, requester=requester)

    def request_status(
        run_context: RunContext, team_name: str, name: str, kind: str = "", environment: str = ""
    ) -> str:
        requester = _requester(run_context)
        if authorization and requester is None:
            return NO_IDENTITY
        return tools.request_status(team_name, name, kind, environment, requester=requester)

    def open_gitops_pr(
        run_context: RunContext,
        manifests: list[dict[str, Any]],
        request: dict[str, Any],
        choices: list[dict[str, str]],
        review_points: list[str] | None = None,
    ) -> str:
        requester = _requester(run_context)
        if authorization and requester is None:
            return NO_IDENTITY
        return tools.open_gitops_pr(manifests, request, choices, review_points, requester=requester)

    list_instances.__doc__ = tools.list_instances.__doc__
    request_status.__doc__ = tools.request_status.__doc__
    open_gitops_pr.__doc__ = tools.open_gitops_pr.__doc__
    bound = {tools.list_instances, tools.request_status}
    reads = [t for t in tools.READ_TOOLS if t not in bound]
    return [*reads, list_instances, request_status, open_gitops_pr]


def create_adap(
    *,
    db: BaseDb,
    model: Model | None = None,
    learning: LearningMachine | None = None,
    authorization: bool = True,
) -> Agent:
    """`authorization=False` only where AgentOS verifies no token (local development, evals): any team is served."""
    return Agent(
        id="adap",
        name="ADAP",
        model=model or adap_model(),
        db=db,
        learning=learning,
        # Identity fallback for unauthenticated runs (dev MCP, evals).
        user_id="anonymous-user",
        # The write pauses the run until a human approves the exact call (ADR-0005).
        tools=[Toolkit(name="adap", tools=_tools(authorization), requires_confirmation_tools=[WRITE])],
        tool_call_limit=40,
        instructions=INSTRUCTIONS,
        add_datetime_to_context=True,
        add_history_to_context=True,
        num_history_runs=5,
    )
