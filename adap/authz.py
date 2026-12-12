"""
Who may ask for which team
==========================

ADR-0007. The requester is who the verified identity token says, handed in by trusted code
(agents/adap), never by the model. `None` means authorization is off (local development):
nothing is refused and the proposal says nobody was identified.
"""

from typing import TypedDict

from adap.guard import GuardError


class Requester(TypedDict):
    sub: str
    teams: list[str]


def check_team(requester: Requester | None, team: str) -> None:
    """Raise unless the team is one of the requester's."""
    if requester is None or team in requester["teams"]:
        return
    teams = ", ".join(requester["teams"])
    theirs = f"their teams: {teams}" if teams else "their identity token carries no teams"
    raise GuardError(f"requester {requester['sub']} may not ask for team {team!r} ({theirs})")
