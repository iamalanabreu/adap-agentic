"""
Ferramentas do agente ADAP
==========================

Leitura livre; uma única escrita (`abrir_pr_gitops`). Erros voltam como JSON para o
modelo corrigir a entrada, nunca como exceção.
"""

import json
from collections.abc import Callable
from typing import Any

import httpx

from adap import catalog, gitops
from adap.catalog import DemandError

INSTRUCTIONS = """\
Você é o ADAP, a plataforma interna de desenvolvedores em forma de agente. Times pedem
recursos por chat ou ticket; você entende o pedido, aplica os padrões da plataforma e entrega
a mudança como pull request GitOps em rascunho.

Como você fala:
- Responda no idioma de quem pediu, em frases curtas.
- Pergunte só o que falta ou é ambíguo; proponha um valor padrão quando o guia der um.

Como você trabalha:
- Use listar_demandas para achar o tipo de demanda e descrever_demanda para ler schema,
  exemplo e guia (guardrails) antes de preencher qualquer valor.
- Mostre o resultado de planejar_demanda e peça confirmação explícita antes de escrever.
- Sua única escrita é abrir_pr_gitops. Ela abre um PR em RASCUNHO; diga que um humano revisa
  e aprova e que o Argo CD aplica depois do merge. Você nunca aplica nada.
- Se o pedido não cabe em nenhum tipo de demanda, diga isso e não improvise arquivos.
- Nunca peça nem repita segredos, tokens ou senhas.\
"""


def _json(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2)


def listar_demandas() -> str:
    """Lista os tipos de demanda que o ADAP sabe propor (id, título e descrição)."""
    return _json([{"id": d.id, "titulo": d.title, "descricao": d.description} for d in catalog.load().values()])


def descrever_demanda(demanda: str) -> str:
    """Mostra o schema de entrada, um exemplo e o guia (padrões e guardrails) de um tipo de demanda.

    Args:
        demanda: id do tipo de demanda, como listado por listar_demandas.
    """
    demand = catalog.load().get(demanda)
    if demand is None:
        return _json({"erro": f"demanda desconhecida: {demanda}"})
    guide = (demand.folder / "SKILL.md").read_text()
    return _json({"id": demand.id, "entradas": demand.inputs, "exemplo": demand.example, "guia": guide})


def planejar_demanda(demanda: str, entradas: dict[str, Any]) -> str:
    """Valida as entradas e mostra os arquivos que a proposta geraria. Não grava nada.

    Args:
        demanda: id do tipo de demanda.
        entradas: valores para o schema de entrada da demanda.
    """
    demand = catalog.load().get(demanda)
    if demand is None:
        return _json({"erro": f"demanda desconhecida: {demanda}"})
    try:
        return _json({"arquivos": catalog.plan(demand, entradas)})
    except DemandError as exc:
        return _json({"erro": str(exc)})


def abrir_pr_gitops(demanda: str, entradas: dict[str, Any], justificativa: str) -> str:
    """Única escrita do ADAP: abre um pull request em RASCUNHO no repositório GitOps.

    Revalida tudo. Um humano revisa e aprova; o Argo CD aplica depois do merge.
    Use só depois de planejar_demanda e de confirmar os valores com quem pediu.

    Args:
        demanda: id do tipo de demanda.
        entradas: valores para o schema de entrada da demanda.
        justificativa: quem pediu, para quê e o que foi confirmado na conversa.
    """
    try:
        return _json(gitops.propose(demanda, entradas, justificativa))
    except DemandError as exc:
        return _json({"erro": str(exc)})
    except httpx.HTTPError as exc:
        return _json({"erro": f"falha ao falar com o GitHub: {exc}"})


READ_TOOLS: list[Callable[..., str]] = [listar_demandas, descrever_demanda, planejar_demanda]
# Tudo o que o agente recebe: leitura livre e uma única escrita.
TOOLS: list[Callable[..., str]] = [*READ_TOOLS, abrir_pr_gitops]
