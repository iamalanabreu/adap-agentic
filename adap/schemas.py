"""
Schemas dos tipos que o ADAP pode propor
========================================

Fonte única: os CRDs oficiais do Azure Service Operator, numa versão fixa
(`platform/crds.lock.json`, conferida por sha256), mais os tipos que as RGDs do kro em
`plugins/*/assets/platform/rgd.yaml` criam. Nada de schema escrito à mão por recurso.

Baixar os CRDs: `python -m adap.schemas` (fica em ~/.cache/adap ou ADAP_CRDS_CACHE).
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
    """Baixa os CRDs fixados no lock e recusa o arquivo se o sha256 não bater."""
    path = bundle_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    with httpx.stream("GET", LOCK["url"], follow_redirects=True, timeout=120) as response:
        response.raise_for_status()
        data = b"".join(response.iter_bytes())
    if hashlib.sha256(data).hexdigest() != LOCK["sha256"]:
        raise ValueError("sha256 dos CRDs do ASO não confere com platform/crds.lock.json")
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
    """Tipos criados pelas RGDs do kro (caminhos dourados), com spec fechado."""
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
            description=f"Caminho dourado: {path.parent.parent.parent.name}",
        )
    return kinds


@cache
def index() -> dict[tuple[str, str], Kind]:
    """Todos os tipos conhecidos. Sem os CRDs baixados, só os caminhos dourados (falha fechada)."""
    kinds = load_rgds()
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
