"""
Schemas of the types ADAP can propose
=====================================

Single source: the official Azure Service Operator CRDs at a pinned version
(`platform/crds.lock.json`, checked by sha256), plus the types the kro RGDs in
`plugins/*/assets/platform/rgd.yaml` create, plus ADAP's own kinds: the contracts in
`contracts/` that carry `x-adap-kind`. No hand-written schema per resource.

The Kubernetes types the `workload` golden path creates (ServiceAccount, ConfigMap, Service,
Deployment), and the other pod-template types the cluster rules cover (StatefulSet, DaemonSet),
come from Kubernetes' own OpenAPI at a pinned version (`platform/kubernetes.lock.json`). They are only
used to check that golden path's templates and the cluster rules: the agent cannot propose them.

The Argo CD API description at a pinned version (`platform/argocd.lock.json`) only checks, in the tests,
that the calls and fields `adap/status.py` reads exist in the Argo CD the platform runs.

Download them: `python -m adap.schemas` (stored in ~/.cache/adap or ADAP_CRDS_CACHE).
"""

import hashlib
import json
import re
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
KUBERNETES_LOCK = json.loads((ROOT / "platform" / "kubernetes.lock.json").read_text())
ARGOCD_LOCK = json.loads((ROOT / "platform" / "argocd.lock.json").read_text())
# (apiVersion, kind, plural, OpenAPI document, schema name)
KUBERNETES_TYPES = [
    ("v1", "ServiceAccount", "serviceaccounts", "api__v1_openapi.json", "io.k8s.api.core.v1.ServiceAccount"),
    ("v1", "Service", "services", "api__v1_openapi.json", "io.k8s.api.core.v1.Service"),
    ("v1", "ConfigMap", "configmaps", "api__v1_openapi.json", "io.k8s.api.core.v1.ConfigMap"),
    ("apps/v1", "Deployment", "deployments", "apis__apps__v1_openapi.json", "io.k8s.api.apps.v1.Deployment"),
    ("apps/v1", "StatefulSet", "statefulsets", "apis__apps__v1_openapi.json", "io.k8s.api.apps.v1.StatefulSet"),
    ("apps/v1", "DaemonSet", "daemonsets", "apis__apps__v1_openapi.json", "io.k8s.api.apps.v1.DaemonSet"),
]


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


def kubernetes_dir() -> Path:
    return _cache_dir() / f"kubernetes-{KUBERNETES_LOCK['kubernetes_version']}"


def argocd_path() -> Path:
    return _cache_dir() / f"argocd-{ARGOCD_LOCK['argocd_version']}-swagger.json"


def load_argocd() -> dict[str, Any]:
    """The pinned Argo CD API description (Swagger 2.0), for tests only."""
    found: dict[str, Any] = json.loads(argocd_path().read_text())
    return found


def download(url: str, sha256: str, path: Path, *, client: httpx.Client | None = None) -> Path:
    """Download a pinned file; refuse it, writing nothing, if its sha256 does not match the lock."""
    http = client or httpx.Client(follow_redirects=True, timeout=120)
    with http:
        response = http.get(url)
        response.raise_for_status()
    if hashlib.sha256(response.content).hexdigest() != sha256:
        raise ValueError(f"sha256 of {url} does not match its lock")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)
    return path


def fetch() -> Path:
    """Download the ASO CRDs, the Kubernetes OpenAPI and the Argo CD API pinned in the locks, checking each sha256."""
    download(ARGOCD_LOCK["url"], ARGOCD_LOCK["sha256"], argocd_path())
    for doc in KUBERNETES_LOCK["documents"]:
        download(doc["url"], doc["sha256"], kubernetes_dir() / doc["file"])
    return download(LOCK["url"], LOCK["sha256"], bundle_path())


def _inline(node: Any, defs: dict[str, Any], seen: frozenset[str] = frozenset()) -> Any:
    """The schema with every `$ref` replaced by its definition, and a lone `allOf` merged in place."""
    if isinstance(node, list):
        return [_inline(item, defs, seen) for item in node]
    if not isinstance(node, dict):
        return node
    if "$ref" in node:
        name = node["$ref"].rsplit("/", 1)[-1]
        rest = {k: v for k, v in node.items() if k != "$ref"}
        target = {} if name in seen else _inline(defs[name], defs, seen | {name})
        return {**_inline(rest, defs, seen), **target}
    out = {k: _inline(v, defs, seen) for k, v in node.items()}
    if isinstance(out.get("allOf"), list) and len(out["allOf"]) == 1:
        out = {**{k: v for k, v in out.items() if k != "allOf"}, **out["allOf"][0]}
    return out


def load_kubernetes(folder: Path | None = None) -> dict[tuple[str, str], Kind]:
    """The Kubernetes types the workload golden path creates. Not part of index(): not proposable."""
    folder = kubernetes_dir() if folder is None else folder
    docs: dict[str, dict[str, Any]] = {}
    kinds: dict[tuple[str, str], Kind] = {}
    for api_version, kind, plural, document, name in KUBERNETES_TYPES:
        if document not in docs:
            docs[document] = json.loads((folder / document).read_text())["components"]["schemas"]
        schema = _inline(docs[document][name], docs[document], frozenset({name}))
        kinds[(api_version, kind)] = Kind(
            api_version=api_version,
            kind=kind,
            plural=plural,
            namespaced=True,
            schema=schema,
            description=(schema.get("description") or "")[:300],
        )
    return kinds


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
    if kind == "map[string]string":
        return {"type": "object", "additionalProperties": {"type": "string"}}
    out: dict[str, Any] = {"type": {"string": "string", "integer": "integer", "boolean": "boolean"}.get(kind, "string")}
    for marker, value in re.findall(r"\b(minimum|maximum)=(-?\d+)\b", field):
        out[marker] = int(value)
    return out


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
