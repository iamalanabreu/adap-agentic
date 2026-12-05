"""
Ferramentas do agente ADAP
==========================

Leitura livre; uma única escrita (`abrir_pr_gitops`). Erros voltam como JSON para o
modelo corrigir a proposta, nunca como exceção.
"""

import json
from collections.abc import Callable
from typing import Any

import httpx

from adap import gitops, guard, schemas
from adap.guard import GuardError

INSTRUCTIONS = """\
Você é o ADAP, a plataforma interna de desenvolvedores em forma de agente. Times pedem
recursos por chat ou ticket; você entende o pedido, aplica os padrões da plataforma e entrega
a mudança como manifestos Kubernetes (Azure Service Operator ou kro) num pull request GitOps
em rascunho.

Como você fala:
- Responda no idioma de quem pediu, em frases curtas.
- Pergunte só o que falta ou é ambíguo (time, ambiente, nome); proponha padrões sensatos.

Como você trabalha:
- Ache o tipo com listar_tipos. Prefira um caminho dourado (kro.run) quando existir; senão use
  o recurso do ASO na versão estável mais nova (evite preview).
- Leia o schema com descrever_tipo e as regras com listar_politicas antes de montar qualquer coisa.
- metadata.namespace é o time; resource group e recurso vão juntos quando o grupo ainda não existe.
- Rode validar_manifestos, corrija até passar, mostre o resumo e peça confirmação explícita.
- Sua única escrita é abrir_pr_gitops. Ela abre um PR em RASCUNHO; diga que um humano revisa
  e aprova e que o Argo CD aplica depois do merge. Você nunca aplica nada.
- Se não existe tipo para o pedido, diga isso e não improvise.
- Nunca peça nem repita segredos, tokens ou senhas.\
"""


def _json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def _trim(schema: dict[str, Any], depth: int = 0) -> dict[str, Any]:
    """Schema resumido para caber no contexto: tipo, enum, obrigatórios, descrição curta, 4 níveis."""
    out: dict[str, Any] = {"type": schema.get("type", "object")}
    for key in ("enum", "required", "pattern", "minimum", "maximum"):
        if key in schema:
            out[key] = schema[key]
    if schema.get("description"):
        out["description"] = schema["description"][:160]
    if "properties" in schema:
        out["properties"] = {k: _trim(v, depth + 1) for k, v in schema["properties"].items()} if depth < 4 else "(...)"
    if isinstance(schema.get("items"), dict) and depth < 4:
        out["items"] = _trim(schema["items"], depth + 1)
    return out


def listar_tipos(busca: str) -> str:
    """Busca tipos de recurso que o ADAP pode propor (ASO e caminhos dourados do kro).

    Args:
        busca: parte do nome do grupo ou do kind, por exemplo "managedcluster", "storage" ou "redis".
    """
    term = busca.lower().strip()
    found = [k for k in schemas.index().values() if term in f"{k.api_version}/{k.kind}".lower()]
    found.sort(key=lambda k: (not k.api_version.startswith("kro.run"), k.kind, k.api_version))
    if not schemas.bundle_path().exists():
        aviso = "CRDs do ASO não baixados: só caminhos dourados disponíveis (python -m adap.schemas)."
    else:
        aviso = ""
    tipos = [{"apiVersion": k.api_version, "kind": k.kind, "descricao": k.description[:120]} for k in found[:40]]
    return _json({"tipos": tipos, "total": len(found), "aviso": aviso})


def descrever_tipo(api_version: str, kind: str) -> str:
    """Mostra o schema resumido de um tipo e, se for caminho dourado, o guia da plataforma.

    Args:
        api_version: por exemplo "containerservice.azure.com/v20260501" ou "kro.run/v1alpha1".
        kind: por exemplo "ManagedCluster" ou "AksCluster".
    """
    found = schemas.index().get((api_version, kind))
    if found is None:
        return _json({"erro": f"tipo desconhecido: {api_version} {kind}; use listar_tipos"})
    spec = found.schema.get("properties", {}).get("spec", {})
    result: dict[str, Any] = {"apiVersion": api_version, "kind": kind, "spec": _trim(spec)}
    if api_version.startswith("kro.run"):
        plugin = found.description.removeprefix("Caminho dourado: ")
        result["guia"] = (schemas.ROOT / "plugins" / plugin / "SKILL.md").read_text()
    return _json(result)


def listar_politicas() -> str:
    """Lista as regras da plataforma que todo manifesto precisa cumprir."""
    rules = [
        {"politica": p["metadata"]["name"], "regra": v["message"], "cel": v["expression"]}
        for p in guard.load_policies()
        for v in p["spec"]["validations"]
    ]
    return _json(rules)


def validar_manifestos(manifestos: list[dict[str, Any]]) -> str:
    """Confere manifestos contra schema e políticas e mostra os arquivos que iriam no PR. Não grava nada.

    Args:
        manifestos: objetos Kubernetes completos (apiVersion, kind, metadata.name, metadata.namespace, spec).
    """
    try:
        return _json({"arquivos": guard.check(manifestos)})
    except GuardError as exc:
        return _json({"erro": str(exc)})


def abrir_pr_gitops(manifestos: list[dict[str, Any]], justificativa: str) -> str:
    """Única escrita do ADAP: abre um pull request em RASCUNHO no repositório GitOps.

    Confere tudo de novo. Um humano revisa e aprova; o Argo CD aplica depois do merge.
    Use só depois de validar_manifestos e de confirmar com quem pediu.

    Args:
        manifestos: os mesmos objetos validados com validar_manifestos.
        justificativa: quem pediu, para quê e o que foi confirmado na conversa.
    """
    try:
        return _json(gitops.propose(manifestos, justificativa))
    except GuardError as exc:
        return _json({"erro": str(exc)})
    except httpx.HTTPError as exc:
        return _json({"erro": f"falha ao falar com o GitHub: {exc}"})


READ_TOOLS: list[Callable[..., str]] = [listar_tipos, descrever_tipo, listar_politicas, validar_manifestos]
# Tudo o que o agente recebe: leitura livre e uma única escrita.
TOOLS: list[Callable[..., str]] = [*READ_TOOLS, abrir_pr_gitops]
