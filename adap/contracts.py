"""
Contracts
=========

The JSON Schemas in `contracts/` (ADR-0004) and the house standards in `knowledge/standards/`
(ADR-0003). Validation errors come back as one line per problem, for the model to fix.
"""

import json
from functools import cache
from pathlib import Path
from typing import Any

import yaml
from jsonschema import Draft202012Validator

from adap.schemas import ROOT

CONTRACTS = ROOT / "contracts"
STANDARDS = ROOT / "knowledge" / "standards"


@cache
def _validator(name: str) -> Draft202012Validator:
    schema = json.loads((CONTRACTS / f"{name}.schema.json").read_text())
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def errors(name: str, data: Any) -> list[str]:
    """Problems of `data` against contracts/<name>.schema.json; empty when valid."""
    return [
        f"{'/'.join(map(str, e.absolute_path)) or '.'}: {e.message}"
        for e in sorted(_validator(name).iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))
    ]


def standard_path(api_version: str, kind: str) -> Path:
    return STANDARDS / api_version.split("/")[0] / f"{kind.lower()}.yaml"


def standard(api_version: str, kind: str) -> dict[str, Any] | None:
    """The house standard for a kind, or None. A note that breaks the contract raises: it must never be half-read."""
    path = standard_path(api_version, kind)
    if not path.exists():
        return None
    note = yaml.safe_load(path.read_text())
    problems = errors("standard", note)
    if problems or note["kind"] != kind or note["apiVersion"].split("/")[0] != api_version.split("/")[0]:
        raise ValueError(f"{path}: invalid house standard: {'; '.join(problems) or 'group or kind mismatch'}")
    return note
