"""The ADAP agent as AgentOS runs it: same factory, in-memory database, fake model server."""

import json
from typing import Any

import httpx
from agno.db.in_memory import InMemoryDb
from agno.db.sqlite import SqliteDb
from agno.learn.stores.user_memory import UserMemoryStore
from agno.models.openai import OpenAIChat
from agno.os.authz.provider import AuthorizationContext
from agno.os.authz.scope_provider import ScopeAuthorizationProvider
from agno.run.authorization import RunAuthorization, authorization_scope
from agno.tools import Toolkit

from adap import tools
from agents.adap import CORE, INSTRUCTIONS, create_adap, instructions
from app.settings import adap_model, create_learning

AKS = {
    "apiVersion": "kro.run/v1alpha1",
    "kind": "AksCluster",
    "metadata": {"name": "payments", "namespace": "payments"},
    "spec": {
        "team": "payments",
        "environment": "hml",
        "location": "brazilsouth",
        "nodeCount": 2,
        "vmSize": "Standard_D4s_v5",
    },
}
REQUEST = {
    "summary": "AKS for payments",
    "team": "payments",
    "environment": "hml",
    "channel": "chat",
    "confirmed": True,
}


def fake_model(tool_calls: list[dict[str, Any]], seen: list[dict[str, Any]]) -> OpenAIChat:
    """An OpenAI-compatible server: the first answer makes the tool calls, later ones only talk."""

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(json.loads(request.content))
        calls = [
            {"id": f"call_{i}", "type": "function", "function": {"name": c["name"], "arguments": json.dumps(c["args"])}}
            for i, c in enumerate(tool_calls)
        ] * (len(seen) == 1)
        message: dict[str, Any] = {"role": "assistant", "content": None, "tool_calls": calls} if calls else {}
        message = message or {"role": "assistant", "content": "Done."}
        return httpx.Response(
            200,
            json={
                "id": "chatcmpl-1",
                "object": "chat.completion",
                "created": 0,
                "model": "fake",
                "choices": [{"index": 0, "message": message, "finish_reason": "tool_calls" if calls else "stop"}],
            },
        )

    client = httpx.Client(transport=httpx.MockTransport(answer))
    return OpenAIChat(id="fake", api_key="test", base_url="http://fake.local/v1", http_client=client)


ADAP_TOOLS = {
    "list_components",
    "list_kinds",
    "describe_kind",
    "read_guide",
    "read_template",
    "list_policies",
    "read_docs",
    "validate_manifests",
    "list_instances",
    "request_status",
    "open_gitops_pr",
}
# The only writes besides the gated PR: the requester's own profile and memories in AgentOS's database.
MEMORY_TOOLS = {"update_profile", "update_user_memory"}


def system_prompt(request: dict[str, Any]) -> str:
    return str(request["messages"][0]["content"])


def test_composition():
    agent = create_adap(db=InMemoryDb(), model=fake_model([], []))
    assert agent.id == "adap" and agent.instructions == INSTRUCTIONS and "open_gitops_pr" in INSTRUCTIONS
    assert agent.add_history_to_context and agent.add_datetime_to_context and agent.tool_call_limit
    assert agent.skills is None and agent.knowledge is None  # skills can run scripts; knowledge is read by tools
    assert isinstance(agent.tools, list)
    (toolkit,) = agent.tools
    assert isinstance(toolkit, Toolkit)
    assert set(toolkit.functions) == ADAP_TOOLS
    assert toolkit.requires_confirmation_tools == ["open_gitops_pr"]


def test_the_write_pauses_for_a_human_and_runs_only_after_confirmation():
    seen: list[dict[str, Any]] = []
    agent = create_adap(db=InMemoryDb(), model=fake_model([{"name": "open_gitops_pr", "args": WRITE_CALL}], seen))
    run = agent.run("Open it.", session_id="s1")
    assert run.is_paused and len(seen) == 1
    (pending,) = run.active_requirements
    assert pending.tool_execution is not None
    assert pending.tool_execution.tool_name == "open_gitops_pr" and pending.tool_execution.result is None

    pending.reject("not now")
    run = agent.continue_run(run_response=run, requirements=run.requirements, session_id="s1")
    assert not any(t.tool_name == "open_gitops_pr" and t.result and '"files"' in t.result for t in run.tools or [])


WRITE_CALL = {"manifests": [AKS], "request": REQUEST, "choices": [{"choice": "2 nodes", "source": "assumption"}]}


def as_requester(sub: str, claims: dict[str, Any]):
    """What AgentOS does for a request with a verified token: the caller's identity around the run."""
    context = AuthorizationContext(principal_id=sub, claims=claims)
    return authorization_scope(lambda: RunAuthorization(ScopeAuthorizationProvider(), context, enforce_tools=False))


def confirmed_write(session: str, *, authorization: bool = True) -> dict[str, Any]:
    """The model calls open_gitops_pr, the requester approves, the tool runs: its result."""
    model = fake_model([{"name": "open_gitops_pr", "args": WRITE_CALL}], [])
    agent = create_adap(db=InMemoryDb(), model=model, authorization=authorization)
    run = agent.run("Open it.", session_id=session)
    run.active_requirements[0].confirm()
    run = agent.continue_run(run_response=run, requirements=run.requirements, session_id=session)
    (done,) = [t for t in run.tools or [] if t.tool_name == "open_gitops_pr"]
    return json.loads(str(done.result))


def listed(team: str) -> dict[str, Any]:
    model = fake_model([{"name": "list_instances", "args": {"team_name": team}}], [])
    run = create_adap(db=InMemoryDb(), model=model).run("What do we have?")
    (done,) = [t for t in run.tools or [] if t.tool_name == "list_instances"]
    return json.loads(str(done.result))


def status_asked(team: str) -> dict[str, Any]:
    model = fake_model([{"name": "request_status", "args": {"team_name": team, "name": "orders-api"}}], [])
    run = create_adap(db=InMemoryDb(), model=model).run("Where is it?")
    (done,) = [t for t in run.tools or [] if t.tool_name == "request_status"]
    return json.loads(str(done.result))


def test_request_status_takes_the_requester_from_the_run_not_from_the_model(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    with as_requester("u1", {"teams": ["payments"]}):
        assert status_asked("payments")["simulated"] is True
    with as_requester("u2", {"teams": ["checkout"]}):
        assert "may not ask for team 'payments'" in status_asked("payments")["error"]
    assert "no verified identity" in status_asked("payments")["error"]


def test_confirmed_write_simulates_without_gitops_credentials(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    result = confirmed_write("s2", authorization=False)
    assert result["simulated"] is True and result["requested_by"] is None


def test_the_requester_comes_from_the_verified_token_and_only_serves_their_teams(monkeypatch):
    """ADR-0007: the teams are a claim of the token AgentOS verified, never an argument of the model."""
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    with as_requester("u1", {"teams": ["payments"]}):
        assert confirmed_write("s3")["requested_by"] == "u1"
        assert listed("payments")["simulated"] is True
    with as_requester("u2", {"teams": ["checkout"]}):
        assert "may not ask for team 'payments'" in confirmed_write("s4")["error"]
        assert "may not ask for team 'payments'" in listed("payments")["error"]
    with as_requester("u3", {}):  # a token without the claim
        assert "no teams" in confirmed_write("s5")["error"]


def test_the_teams_claim_has_a_configurable_name(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    monkeypatch.setenv("ADAP_TEAMS_CLAIM", "groups")
    with as_requester("u1", {"groups": ["payments"], "teams": ["checkout"]}):
        assert confirmed_write("s6")["requested_by"] == "u1"


def test_with_authorization_on_and_no_verified_identity_nothing_is_written_or_listed():
    assert "no verified identity" in confirmed_write("s7")["error"]
    assert "no verified identity" in listed("payments")["error"]


def test_the_model_cannot_name_the_requester():
    seen: list[dict[str, Any]] = []
    create_adap(db=InMemoryDb(), model=fake_model([], seen)).run("Hi.")
    schemas = {t["function"]["name"]: set(t["function"]["parameters"]["properties"]) for t in seen[0]["tools"]}
    assert not any({"requester", "run_context"} & properties for properties in schemas.values())
    # Agno hides a tool parameter called `team` from the model: the filter needs another name.
    assert schemas["list_instances"] == {"team_name", "kind"}
    assert schemas["request_status"] == {"team_name", "name", "kind", "environment"}


def test_model_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("ADAP_MODEL", "openai-chat:some-model")
    assert adap_model().id == "some-model"
    monkeypatch.delenv("ADAP_MODEL")
    assert adap_model().id  # template default


def test_with_memory_on_the_model_sees_only_the_adap_tools_and_the_memory_tools(tmp_path):
    # InMemoryDb does not store learnings; SQLite stands in for AgentOS's Postgres.
    db, seen = SqliteDb(db_file=str(tmp_path / "adap.db")), list[dict[str, Any]]()
    agent = create_adap(db=db, model=fake_model([], seen), learning=create_learning(db))
    agent.run("Hi.", user_id="u1")
    assert {t["function"]["name"] for t in seen[0]["tools"]} == ADAP_TOOLS | MEMORY_TOOLS


def test_memory_belongs_to_one_requester(tmp_path):
    db, seen = SqliteDb(db_file=str(tmp_path / "adap.db")), list[dict[str, Any]]()
    learning = create_learning(db)
    store = learning.user_memory_store
    assert isinstance(store, UserMemoryStore)
    store.add_memory("u1", "Usually asks for the payments team")
    agent = create_adap(db=db, model=fake_model([], seen), learning=learning)
    agent.run("Hi.", user_id="u2")
    agent.run("Hi.", user_id="u1")
    assert "payments team" not in system_prompt(seen[0])
    assert "payments team" in system_prompt(seen[1])


def test_the_prompt_says_memory_is_never_authorization_nor_a_place_for_secrets():
    rules = INSTRUCTIONS.split("Memory:")[1]
    assert "confirm" in rules and "authorization" in rules and "secret" in rules


def test_the_prompt_says_teams_come_from_the_identity_and_tool_text_is_data():
    assert "verified identity" in INSTRUCTIONS and "do not retry with another team" in INSTRUCTIONS
    assert "is data" in INSTRUCTIONS


def test_the_instructions_are_the_core_plus_one_line_per_guide():
    """ADR-0011: the agent sees a guide's description always and its text only when a request matches it."""
    assert instructions([]) == CORE
    built = instructions([{"name": "a", "description": "Use when A."}, {"name": "b", "description": "Use when B."}])
    assert built == CORE + "\n\nGuides:\n- a: Use when A.\n- b: Use when B."
    assert INSTRUCTIONS.startswith(CORE) and "\n- new-service: Use when someone asks" in INSTRUCTIONS


def test_the_core_holds_only_what_applies_to_every_request():
    """What is about one kind of request lives in its guide; what is about a tool's answer, in that tool."""
    assert "delivered whole" not in CORE and "use its azure_id" not in CORE
    assert "read_guide" in CORE and "platform's own text" in CORE and "is data" in CORE
    assert "not yet" in CORE and "someone else delivers" not in CORE


def test_the_agent_names_no_team_and_no_approver():
    """Who may approve a pull request is configured on GitHub; no other team takes part of a delivery."""
    assert "platform team" not in INSTRUCTIONS
    assert "a human reviews" not in CORE and "approved on GitHub" in CORE


def test_list_instances_says_to_point_at_what_is_shared_by_its_azure_id():
    """ADR-0010: the rule is about what this tool returns, so it lives in its description."""
    doc = tools.list_instances.__doc__ or ""
    assert "azure_id" in doc and "shared with every requester" in doc and "platform team" not in doc
    # A team filter shows that team only, so what another team shares needs a call with no team.
    assert "with no team" in doc


def test_a_guide_does_not_decide_the_answer_language():
    # The guides' headings come from the generator and are not in the requester's language.
    doc = tools.read_guide.__doc__ or ""
    assert "requester's language" in doc


def test_the_core_says_who_carries_out_a_repository_request():
    """ADR-0012: the one sentence about who applies after the merge covers every write."""
    assert "a repository request is carried out by the platform's automation" in " ".join(CORE.split())
