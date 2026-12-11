"""
Talk to the ADAP agent over the AgentOS REST API, as a requester and as the reviewer (docs/e2e.md).

    python scripts/e2e_chat.py say <session> "message"
    python scripts/e2e_chat.py approve <session>
    python scripts/e2e_chat.py reject <session> "reason"

AGENTOS_URL defaults to http://127.0.0.1:8000. The last run of each session is saved in .e2e/.
With authorization on (RUNTIME_ENV other than dev), put the requester's JWT in AGENTOS_TOKEN.
"""

import json
import os
import sys
from pathlib import Path
from typing import Any

import httpx

SAVED = Path(".e2e")
USER = "e2e-requester"


def show(session: str, response: httpx.Response) -> None:
    response.raise_for_status()
    run = response.json()
    SAVED.mkdir(exist_ok=True)
    (SAVED / f"last-{session}.json").write_text(json.dumps(run, indent=1, default=str))
    tools = run.get("tools") or []
    summary = {
        "run_id": run.get("run_id"),
        "status": run.get("status"),
        "tools_called": [t.get("tool_name") for t in tools],
        "pending": [t.get("tool_name") for t in tools if t.get("requires_confirmation") and t.get("confirmed") is None],
        "content": run.get("content"),
    }
    print(json.dumps(summary, indent=1, ensure_ascii=False))


def main(argv: list[str]) -> None:
    mode, session = argv[0], argv[1]
    token = os.getenv("AGENTOS_TOKEN")
    client = httpx.Client(
        base_url=os.getenv("AGENTOS_URL", "http://127.0.0.1:8000"),
        headers={"Authorization": f"Bearer {token}"} if token else {},
        timeout=600,
        trust_env=False,
    )
    if mode == "say":
        data = {"message": argv[2], "stream": "false", "session_id": session, "user_id": USER}
        show(session, client.post("/agents/adap/runs", data=data))
        return
    if mode not in ("approve", "reject"):
        raise SystemExit(__doc__)
    last: dict[str, Any] = json.loads((SAVED / f"last-{session}.json").read_text())
    tools = last.get("tools") or []
    for tool in tools:
        if tool.get("requires_confirmation") and tool.get("confirmed") is None:
            tool["confirmed"] = mode == "approve"
            if mode == "reject":
                tool["confirmation_note"] = argv[2] if len(argv) > 2 else "rejected by the reviewer"
    data = {"tools": json.dumps(tools), "session_id": session, "user_id": USER, "stream": "false"}
    show(session, client.post(f"/agents/adap/runs/{last['run_id']}/continue", data=data))


if __name__ == "__main__":
    main(sys.argv[1:])
