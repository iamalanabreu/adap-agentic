"""
Schemas of the types ADAP can propose
=====================================

Single source: the official Azure Service Operator CRDs at a pinned version
(`platform/crds.lock.json`, checked by sha256), plus the types the kro RGDs in
`plugins/*/assets/platform/rgd.yaml` create, plus ADAP's own kinds: the contracts in
`contracts/` that carry `x-adap-kind`. No hand-written schema per resource.

Download the CRDs: `python -m adap.schemas` (stored in ~/.cache/adap or ADAP_CRDS_CACHE).
"""

import hashlib
import json
import sys
from dataclasses import asdict, dataclass
from functools import cache
from os import getenv
from pathlib import Path
from typing import Any

import httpx
import yaml

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "platform" / "crds.lock.json").read_text())


@dataclass(frozen=True)
class Kind:
    api_version: str
    kind: str
    plural: str
    namespaced: bool
    schema: dict[str, Any]
    description: str


def _cache_dir() -> Path:
    return Path(getenv("ADAP_CRDS_CACHE", "~/.cache/adap")).expanduser()


def bundle_path() -> Path:
    return _cache_dir() / f"aso-{LOCK['aso_version']}.yaml"


def fetch() -> Path:
    """Download the CRDs pinned in the lock and refuse the file if the sha256 does not match."""
    path = bundle_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with httpx.stream("GET", LOCK["url"], follow_redirects=True, timeout=120) as response:
        response.raise_for_status()
        data = b"".join(response.iter_bytes())
    if hashlib.sha256(data).hexdigest() != LOCK["sha256"]:
        raise ValueError("ASO CRDs sha256 does not match platform/crds.lock.json")
    path.write_bytes(data)
    return path


def load_crds(path: Path) -> dict[tuple[str, str], Kind]:
    kinds: dict[tuple[str, str], Kind] = {}
    for doc in yaml.load_all(path.read_text(), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
        if not doc or doc.get("kind") != "CustomResourceDefinition":
            continue
        spec = doc["spec"]
        for version in spec["versions"]:
            if not version.get("served") or version["name"].endswith("storage") or version.get("deprecated"):
                continue
            schema = version["schema"]["openAPIV3Schema"]
            api_version = f"{spec['group']}/{version['name']}"
            kinds[(api_version, spec["names"]["kind"])] = Kind(
                api_version=api_version,
                kind=spec["names"]["kind"],
                plural=spec["names"]["plural"],
                namespaced=spec["scope"] == "Namespaced",
                schema=schema,
                description=(schema.get("description") or "")[:300],
            )
    return kinds


def _simple(field: str) -> dict[str, Any]:
    kind = field.split("|")[0].strip()
    return {"type": {"string": "string", "integer": "integer", "boolean": "boolean"}.get(kind, "string")}


def load_rgds(root: Path = ROOT / "plugins") -> dict[tuple[str, str], Kind]:
    """Types created by the kro RGDs (golden paths), with a closed spec."""
    kinds: dict[tuple[str, str], Kind] = {}
    for path in sorted(root.glob("*/assets/platform/rgd.yaml")):
        schema = yaml.safe_load(path.read_text())["spec"]["schema"]
        fields = schema.get("spec", {})
        required = [k for k, v in fields.items() if "required=true" in str(v)]
        spec = {"type": "object", "properties": {k: _simple(str(v)) for k, v in fields.items()}, "required": required}
        api_version = f"kro.run/{schema['apiVersion']}"
        kinds[(api_version, schema["kind"])] = Kind(
            api_version=api_version,
            kind=schema["kind"],
            plural=schema["kind"].lower() + "s",
            namespaced=True,
            schema={"type": "object", "properties": {"spec": spec}, "required": ["spec"]},
            description=f"Golden path: {path.parent.parent.parent.name}",
        )
    return kinds


def load_contract_kinds(root: Path = ROOT / "contracts") -> dict[tuple[str, str], Kind]:
    """ADAP's own kinds: the contracts that carry `x-adap-kind`, carried out by the platform's automation."""
    kinds: dict[tuple[str, str], Kind] = {}
    for path in sorted(root.glob("*.schema.json")):
        contract = json.loads(path.read_text())
        own = contract.get("x-adap-kind")
        if not own:
            continue
        schema = {k: v for k, v in contract.items() if not k.startswith(("$", "x-"))}
        kinds[(own["apiVersion"], own["kind"])] = Kind(
            api_version=own["apiVersion"],
            kind=own["kind"],
            plural=own["kind"].lower() + "s",
            namespaced=True,
            schema=schema,
            description=contract.get("description", ""),
        )
    return kinds


@cache
def index() -> dict[tuple[str, str], Kind]:
    """Every known type. Without the downloaded CRDs, only the golden paths and ADAP's own kinds (fail closed)."""
    kinds = {**load_rgds(), **load_contract_kinds()}
    bundle = bundle_path()
    if not bundle.exists():
        return kinds
    cached = bundle.with_suffix(".index.json")
    if cached.exists():
        crds = {(k["api_version"], k["kind"]): Kind(**k) for k in json.loads(cached.read_text())}
    else:
        crds = load_crds(bundle)
        cached.write_text(json.dumps([asdict(k) for k in crds.values()]))
    return {**crds, **kinds}


if __name__ == "__main__":
    print(fetch(), file=sys.stderr)
