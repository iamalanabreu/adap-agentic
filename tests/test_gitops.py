"""Saída travada: a única escrita abre PR em rascunho, e só com entrada válida."""

import json

import httpx
import pytest

from adap import gitops
from adap.guard import GuardError


def github_fake(calls: list):
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content) if request.content else None
        calls.append((request.method, request.url.path, body))
        path = request.url.path
        if path.endswith("/git/ref/heads/main"):
            return httpx.Response(200, json={"object": {"sha": "base"}})
        if path.endswith("/git/commits/base"):
            return httpx.Response(200, json={"tree": {"sha": "tree0"}})
        if path.endswith("/git/trees"):
            return httpx.Response(201, json={"sha": "tree1"})
        if path.endswith("/git/commits"):
            return httpx.Response(201, json={"sha": "c1"})
        if path.endswith("/git/refs"):
            return httpx.Response(201, json={})
        if path.endswith("/pulls"):
            return httpx.Response(201, json={"html_url": "https://github.com/minha-org/gitops/pull/1", "number": 1})
        return httpx.Response(404)

    return httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler))


SPEC = {
    "team": "time-a",
    "environment": "hml",
    "location": "brazilsouth",
    "nodeCount": 2,
    "vmSize": "Standard_D4s_v5",
}


def aks(**spec):
    return [
        {
            "apiVersion": "kro.run/v1alpha1",
            "kind": "AksCluster",
            "metadata": {"name": "pagamentos", "namespace": "time-a"},
            "spec": {**SPEC, **spec},
        }
    ]


def test_abre_pr_draft_com_um_commit(monkeypatch):
    calls: list = []
    result = gitops.propose(
        aks(),
        "Time precisa de cluster para hml.",
        repo="minha-org/gitops",
        token="t",
        client=github_fake(calls),
    )
    assert result["pr"] == "https://github.com/minha-org/gitops/pull/1"
    tree = next(body for method, path, body in calls if path.endswith("/git/trees"))
    assert [item["path"] for item in tree["tree"]] == list(result["arquivos"])
    pr = next(body for method, path, body in calls if path.endswith("/pulls"))
    assert pr["draft"] is True and pr["base"] == "main" and pr["head"].startswith("adap/proposta-")
    assert [m for m, *_ in calls].count("POST") == 4


def test_entrada_invalida_nunca_chega_ao_github():
    calls: list = []
    with pytest.raises(GuardError):
        gitops.propose(
            aks(location="westeurope"),
            "x",
            repo="minha-org/gitops",
            token="t",
            client=github_fake(calls),
        )
    assert calls == []


def test_exige_justificativa():
    with pytest.raises(GuardError, match="justificativa"):
        gitops.propose(aks(), "  ", repo="minha-org/gitops", token="t", client=github_fake([]))


def test_sem_credencial_e_simulacao(monkeypatch):
    monkeypatch.delenv("GITOPS_REPO", raising=False)
    monkeypatch.delenv("GITOPS_TOKEN", raising=False)
    result = gitops.propose(aks(), "Time precisa de cluster.")
    assert result["simulacao"] is True and result["arquivos"]


def test_recusa_repo_malformado():
    with pytest.raises(GuardError, match="GITOPS_REPO"):
        gitops.propose(aks(), "x", repo="../../evil", token="t", client=github_fake([]))


def test_mesma_demanda_gera_mesmo_branch():
    a: list = []
    b: list = []
    gitops.propose(aks(), "x", repo="minha-org/gitops", token="t", client=github_fake(a))
    gitops.propose(aks(), "y", repo="minha-org/gitops", token="t", client=github_fake(b))
    ref = [body["ref"] for _, path, body in a + b if path.endswith("/git/refs")]
    assert ref[0] == ref[1]
