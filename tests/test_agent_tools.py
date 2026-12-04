"""O agente ADAP: livre para ler, uma única porta de escrita."""

import ast
import json
from pathlib import Path

from adap import tools


def test_ferramentas_de_leitura_respondem():
    demandas = json.loads(tools.listar_demandas())
    assert {d["id"] for d in demandas} >= {"cluster-aks", "servico-apim", "recurso-storage", "repo-pipeline"}
    descricao = json.loads(tools.descrever_demanda("cluster-aks"))
    assert descricao["entradas"]["additionalProperties"] is False and "# " in descricao["guia"]
    plano = json.loads(tools.planejar_demanda("cluster-aks", descricao["exemplo"]))
    assert plano["arquivos"]


def test_erros_voltam_como_texto_para_o_modelo_corrigir():
    assert "erro" in json.loads(tools.descrever_demanda("nao-existe"))
    assert "erro" in json.loads(tools.planejar_demanda("cluster-aks", {"name": "X"}))
    assert "erro" in json.loads(tools.abrir_pr_gitops("cluster-aks", {"name": "X"}, "x"))


def test_agente_tem_so_leitura_e_uma_escrita():
    nomes = {t.__name__ for t in tools.TOOLS}
    assert nomes == {"listar_demandas", "descrever_demanda", "planejar_demanda", "abrir_pr_gitops"}


def test_agente_usa_so_tools_e_nao_recebe_skills():
    """Importar o agente exige Postgres; a fiação é conferida no código-fonte."""
    source = (Path(__file__).resolve().parents[1] / "agents" / "adap.py").read_text()
    call = next(
        n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Agent"
    )
    kwargs = {k.arg: ast.unparse(k.value) for k in call.keywords}
    assert kwargs["tools"] == "list(TOOLS)"
    assert "skills" not in kwargs  # o carregador de skills do Agno executa scripts
