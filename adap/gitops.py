"""
Saída travada
=============

A única escrita do ADAP: revalida a demanda, renderiza de novo e abre um pull request
em rascunho no repositório GitOps. Um humano aprova; o Argo CD aplica.
Sem GITOPS_REPO e GITOPS_TOKEN, devolve os arquivos sem gravar nada (simulação).
"""

import hashlib
import json
import re
from os import getenv
from typing import Any

import httpx

from adap import catalog
from adap.catalog import DemandError

REPO = re.compile(r"^[A-Za-z0-9-]+/[A-Za-z0-9._-]+$")


def propose(
    demand_id: str,
    inputs: dict[str, Any],
    justification: str,
    *,
    repo: str | None = None,
    token: str | None = None,
    base: str | None = None,
    client: httpx.Client | None = None,
) -> dict[str, Any]:
    """Valida, renderiza e abre o PR draft. Levanta DemandError antes de qualquer chamada HTTP."""
    demands = catalog.load()
    if demand_id not in demands:
        raise DemandError(f"demanda desconhecida: {demand_id}")
    justification = justification.strip()
    if not justification or len(justification) > 2000:
        raise DemandError("a justificativa é obrigatória (até 2000 caracteres)")
    demand = demands[demand_id]
    files = catalog.plan(demand, inputs)
    digest = hashlib.sha256(json.dumps([demand_id, inputs], sort_keys=True).encode()).hexdigest()[:10]
    repo = repo or getenv("GITOPS_REPO")
    token = token or getenv("GITOPS_TOKEN")
    if not repo or not token:
        return {"simulacao": True, "arquivos": files, "motivo": "GITOPS_REPO ou GITOPS_TOKEN ausente"}
    if not REPO.match(repo):
        raise DemandError("GITOPS_REPO precisa ser dono/repo")
    base = base or getenv("GITOPS_BASE", "main")
    branch = f"adap/{demand_id}-{digest}"
    title = f"[ADAP] {demand.title}: {inputs.get('name', digest)}"
    body = (
        f"Proposta gerada pelo agente ADAP. **Revise antes de aprovar**; o Argo CD aplica após o merge.\n\n"
        f"- Demanda: `{demand_id}`\n- Entradas: `{json.dumps(inputs, sort_keys=True)}`\n\n"
        f"## Justificativa\n\n{justification}\n"
    )
    gh = client or httpx.Client(base_url="https://api.github.com", timeout=30)
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}

    def call(method: str, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        response = gh.request(method, f"/repos/{repo}{path}", json=payload, headers=headers)
        if response.status_code == 422 and path == "/git/refs":
            raise DemandError(f"já existe proposta aberta para esta demanda (branch {branch})")
        response.raise_for_status()
        return response.json()

    with gh:
        head = call("GET", f"/git/ref/heads/{base}")["object"]["sha"]
        base_tree = call("GET", f"/git/commits/{head}")["tree"]["sha"]
        tree = [{"path": p, "mode": "100644", "type": "blob", "content": c} for p, c in files.items()]
        tree_sha = call("POST", "/git/trees", {"base_tree": base_tree, "tree": tree})["sha"]
        commit = call("POST", "/git/commits", {"message": title, "tree": tree_sha, "parents": [head]})["sha"]
        call("POST", "/git/refs", {"ref": f"refs/heads/{branch}", "sha": commit})
        pr = call("POST", "/pulls", {"title": title, "head": branch, "base": base, "body": body, "draft": True})
    return {"simulacao": False, "pr": pr["html_url"], "branch": branch, "arquivos": files}
