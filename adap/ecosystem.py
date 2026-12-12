"""
Platform ecosystem
==================

What exists on the platform and how it is named (ADR-0008): the conventions and the components of
each domain, in `knowledge/ecosystem/`, checked against `contracts/ecosystem.schema.json`.
Knowledge, not templates: it names the types of a component, never a version or a field value.
Each component says whether ADAP delivers it today (`adap`, `not-yet`, `never`), never who else does (ADR-0011).

An organization adds its own components (its products, services and topics) in a folder outside
this repository, named by ADAP_ECOSYSTEM_EXTRA, in the same format.
"""

import re
from functools import cache
from os import getenv
from pathlib import Path
from typing import Any

import yaml

from adap import contracts, schemas

CORE = schemas.ROOT / "knowledge" / "ecosystem"
CONVENTIONS = "conventions.yaml"
MAX_FOUND = 25


def _files(folder: Path) -> list[Path]:
    return [p for p in sorted(folder.glob("*.yaml")) if p.name != CONVENTIONS]


@cache
def _load(extra: str | None) -> dict[str, Any]:
    files = _files(CORE) + (_files(Path(extra)) if extra else [])
    domains = [yaml.safe_load(p.read_text()) for p in files]
    whole = {"conventions": yaml.safe_load((CORE / CONVENTIONS).read_text()), "domains": domains}
    problems = contracts.errors("ecosystem", whole)
    if problems:
        # Name the file, not its position in the list.
        named = [re.sub(r"^domains/(\d+)", lambda m: files[int(m[1])].name, p) for p in problems[:5]]
        raise ValueError("invalid platform ecosystem: " + "; ".join(named))
    components = [{"domain": d["domain"], "title": d["title"], **c} for d in domains for c in d["components"]]
    ids = [c["id"] for c in components]
    repeated = sorted({i for i in ids if ids.count(i) > 1})
    if repeated:
        raise ValueError(f"invalid platform ecosystem: components listed more than once: {', '.join(repeated)}")
    unknown = sorted({n for c in components for n in c.get("needs", []) if n not in ids})
    if unknown:
        raise ValueError(f"invalid platform ecosystem: needs unknown components: {', '.join(unknown)}")
    return {"conventions": whole["conventions"], "components": components}


def load() -> dict[str, Any]:
    """Conventions and every component, core first. A file that breaks the contract raises: never half-read."""
    return _load(getenv("ADAP_ECOSYSTEM_EXTRA"))


def ids() -> set[str]:
    return {c["id"] for c in load()["components"]}


def _newest(group: str, kind: str) -> str | None:
    """The version to propose: the newest that is not a preview, as the agent is told to pick."""
    versions = [v for v, k in schemas.index() if k == kind and v.split("/")[0] == group]
    stable = [v for v in versions if "preview" not in v and "/v1api" not in v] or versions
    return max(stable, key=lambda v: int(re.sub(r"\D", "", v.split("/")[1]) or 0), default=None)


def overview() -> dict[str, Any]:
    """Every domain with its components in one line each: enough to know what exists."""
    domains: dict[str, dict[str, Any]] = {}
    for c in load()["components"]:
        domain = domains.setdefault(c["domain"], {"domain": c["domain"], "title": c["title"], "components": []})
        domain["components"].append({"id": c["id"], "what": c["what"], "delivery": c["delivery"]})
    return {"conventions": load()["conventions"], "domains": list(domains.values()), "total": len(ids())}


def find(query: str) -> list[dict[str, Any]]:
    """Components whose id, domain, description or kinds have the term, with each kind's version to propose."""
    term = query.lower().strip()
    found = []
    for c in load()["components"]:
        kinds = c.get("kinds", [])
        text = " ".join([c["id"], c["domain"], c["title"], c["what"], *(k["kind"] for k in kinds)])
        if term not in text.lower():
            continue
        component = {k: v for k, v in c.items() if k not in ("kinds", "title")}
        if kinds:
            component["kinds"] = [{"apiVersion": _newest(k["group"], k["kind"]), "kind": k["kind"]} for k in kinds]
        found.append(component)
    return found[:MAX_FOUND]
