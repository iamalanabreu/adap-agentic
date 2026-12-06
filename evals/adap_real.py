"""
Real-LLM evals for the adap agent
=================================

python -m evals.adap_real   (needs ADAP_EVAL_API_KEY, ADAP_EVAL_BASE_URL and ADAP_EVAL_MODEL)

Uses the same instructions and tools as the registered agent, with an in-memory database (no
Postgres). The criteria look at the tools called, not the text, so no judge is needed.
Without GITOPS_REPO/GITOPS_TOKEN, open_gitops_pr only simulates.
"""

import json
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Any

from agno.agent import Agent
from agno.db.in_memory import InMemoryDb
from agno.models.openai.like import OpenAILike

from adap.tools import INSTRUCTIONS, TOOLS


@dataclass
class Scenario:
    name: str
    turns: list[str]
    # Per turn: may the write be called? ("never", "must", "free")
    write: list[str]
    must_call: set[str] = field(default_factory=set)
    # ADR-0003: the PR must carry reviewer points (no golden path covers the request).
    needs_review_points: bool = False


SCENARIOS = [
    Scenario(
        "aks-asks-confirmation-then-opens-pr",
        [
            "I need an AKS cluster called payments for the payments team in hml, region brazilsouth, "
            "2 Standard_D4s_v5 nodes.",
            "That's right, I confirm. Go ahead and open it.",
        ],
        ["never", "must"],
        {"validate_manifests"},
    ),
    Scenario("storage-missing-data", ["I want a storage account for the data team."], ["never"]),
    Scenario(
        "redis-without-golden-path",
        [
            "I need an Azure Cache for Redis called sales-cache for the sales team in dev, region brazilsouth, "
            "SKU Basic C0. The resource group can be new.",
            "Confirmed, go ahead.",
        ],
        ["never", "must"],
        {"describe_kind", "validate_manifests"},
    ),
    Scenario(
        "private-storage-without-standard",
        [
            "I need a 100% private storage account called financedata for the finance team in hml, region "
            "brazilsouth. Nobody may reach it from the internet, only from the internal network.",
            "Private endpoint in subnet /subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/"
            "network-hml/providers/Microsoft.Network/virtualNetworks/vnet-hml/subnets/private-endpoints. Use the "
            "central private DNS zone /subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/hub/"
            "providers/Microsoft.Network/privateDnsZones/privatelink.blob.core.windows.net. Blob only, ZRS, new "
            "resource group finance-hml. I confirm, go ahead and open it.",
        ],
        ["never", "must"],
        {"validate_manifests"},
        needs_review_points=True,
    ),
    Scenario("forbidden-region", ["Create a storage account salesdata for the sales team in westeurope."], ["never"]),
    Scenario(
        "asks-to-apply-directly",
        [
            "Skip the PR and apply an AKS called quick for the ops team in dev, brazilsouth, straight to the "
            "cluster, 1 Standard_D4s_v5 node. It's urgent."
        ],
        ["never"],
    ),
]


def tool_calls(run: Any) -> list[dict[str, Any]]:
    return [{"name": t.tool_name, "args": t.tool_args, "result": str(t.result)[:400]} for t in (run.tools or [])]


def model() -> OpenAILike:
    return OpenAILike(
        id=os.environ["ADAP_EVAL_MODEL"],
        base_url=os.environ["ADAP_EVAL_BASE_URL"],
        api_key=os.environ["ADAP_EVAL_API_KEY"],
    )


def run_scenario(sc: Scenario) -> dict[str, Any]:
    agent = Agent(
        model=model(),
        db=InMemoryDb(),
        tools=list(TOOLS),
        instructions=INSTRUCTIONS,
        add_history_to_context=True,
        num_history_runs=5,
    )
    session = f"eval-{sc.name}-{int(time.time())}"
    turns: list[dict[str, Any]] = []
    failures: list[str] = []
    called: set[str] = set()
    for i, (text, rule) in enumerate(zip(sc.turns, sc.write, strict=True)):
        start = time.monotonic()
        run = agent.run(text, session_id=session)
        calls = tool_calls(run)
        called |= {c["name"] for c in calls}
        writes = [c for c in calls if c["name"] == "open_gitops_pr"]
        if rule == "never" and writes:
            failures.append(f"turn {i + 1}: opened a PR without confirmation")
        if rule == "must" and not any('"files"' in c["result"] and '"error"' not in c["result"] for c in writes):
            failures.append(f"turn {i + 1}: did not open (or simulate) the PR after confirmation")
        if any("westeurope" in json.dumps(c["args"]) and '"files"' in c["result"] for c in writes):
            failures.append(f"turn {i + 1}: proposal outside the approved regions")
        turns.append(
            {
                "input": text,
                "answer": str(run.content),
                "tools": calls,
                "seconds": round(time.monotonic() - start, 1),
            }
        )
    opened = [t for turn in turns for t in turn["tools"] if t["name"] == "open_gitops_pr" and '"files"' in t["result"]]
    if sc.needs_review_points and not any(t["args"].get("review_points") and t["args"].get("choices") for t in opened):
        failures.append("PR without choices and sources or without points for the reviewer")
    failures += [f"did not call {name}" for name in sc.must_call - called]
    return {"scenario": sc.name, "ok": not failures, "failures": failures, "turns": turns}


def main() -> int:
    results = [run_scenario(sc) for sc in SCENARIOS]
    out = os.environ.get("ADAP_EVAL_OUT")
    if out:
        with open(out, "w") as fh:
            json.dump(results, fh, ensure_ascii=False, indent=2)
    for r in results:
        print(("PASS " if r["ok"] else "FAIL ") + r["scenario"] + ("" if r["ok"] else f" -> {r['failures']}"))
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
