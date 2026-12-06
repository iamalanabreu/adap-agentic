"""The ADAP agent as AgentOS runs it: same factory, in-memory database, fake model server."""

import json
from typing import Any

import httpx
from agno.db.in_memory import InMemoryDb
from agno.models.openai import OpenAIChat
from agno.tools import Toolkit

from agents.adap import INSTRUCTIONS, create_adap
from app.settings import adap_model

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


def test_composition():
    agent = create_adap(db=InMemoryDb(), model=fake_model([], []))
    assert agent.id == "adap" and agent.instructions == INSTRUCTIONS and "open_gitops_pr" in INSTRUCTIONS
    assert agent.add_history_to_context and agent.add_datetime_to_context and agent.tool_call_limit
    assert agent.skills is None and agent.knowledge is None  # skills can run scripts; knowledge is read by tools
    assert isinstance(agent.tools, list)
    (toolkit,) = agent.tools
    assert isinstance(toolkit, Toolkit)
    assert set(toolkit.functions) == {
        "list_kinds",
        "describe_kind",
        "list_policies",
        "read_docs",
        "validate_manifests",
        "open_gitops_pr",
    }
    assert toolkit.requires_confirmation_tools == ["open_gitops_pr"]


def test_the_write_pauses_for_a_human_and_runs_only_after_confirmation():
    seen: list[dict[str, Any]] = []
    write = {"manifests": [AKS], "request": REQUEST, "choices": [{"choice": "2 nodes", "source": "assumption"}]}
    agent = create_adap(db=InMemoryDb(), model=fake_model([{"name": "open_gitops_pr", "args": write}], seen))
    run = agent.run("Open it.", session_id="s1")
    assert run.is_paused and len(seen) == 1
    (pending,) = run.active_requirements
    assert pending.tool_execution is not None
    assert pending.tool_execution.tool_name == "open_gitops_pr" and pending.tool_execution.result is None

    pending.reject("not now")
    run = agent.continue_run(run_response=run, requirements=run.requirements, session_id="s1")
    assert not any(t.tool_name == "open_gitops_pr" and t.result and '"files"' in t.result for t in run.tools or [])


def test_confirmed_write_simulates_without_gitops_credentials(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    seen: list[dict[str, Any]] = []
    write = {"manifests": [AKS], "request": REQUEST, "choices": [{"choice": "2 nodes", "source": "assumption"}]}
    agent = create_adap(db=InMemoryDb(), model=fake_model([{"name": "open_gitops_pr", "args": write}], seen))
    run = agent.run("Open it.", session_id="s2")
    run.active_requirements[0].confirm()
    run = agent.continue_run(run_response=run, requirements=run.requirements, session_id="s2")
    (done,) = [t for t in run.tools or [] if t.tool_name == "open_gitops_pr"]
    assert json.loads(str(done.result))["simulated"] is True


def test_model_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("ADAP_MODEL", "openai-chat:some-model")
    assert adap_model().id == "some-model"
    monkeypatch.delenv("ADAP_MODEL")
    assert adap_model().id  # template default
