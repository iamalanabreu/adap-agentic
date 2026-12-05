"""O agente ADAP: livre para ler, uma única porta de escrita."""

import ast
import json
from pathlib import Path
from typing import Any

from adap import tools

AKS: dict[str, Any] = {
    "apiVersion": "kro.run/v1alpha1",
    "kind": "AksCluster",
    "metadata": {"name": "pagamentos", "namespace": "pagamentos"},
    "spec": {
        "team": "pagamentos",
        "environment": "hml",
        "location": "brazilsouth",
        "nodeCount": 2,
        "vmSize": "Standard_D4s_v5",
    },
}


def test_ferramentas_de_leitura_respondem():
    tipos = json.loads(tools.listar_tipos("aks"))["tipos"]
    assert {"apiVersion": "kro.run/v1alpha1", "kind": "AksCluster"}.items() <= tipos[0].items()
    descricao = json.loads(tools.descrever_tipo("kro.run/v1alpha1", "AksCluster"))
    assert "nodeCount" in descricao["spec"]["properties"] and "# " in descricao["guia"]
    assert json.loads(tools.listar_politicas())
    assert json.loads(tools.validar_manifestos([AKS]))["arquivos"]


def test_erros_voltam_como_texto_para_o_modelo_corrigir():
    errado = {**AKS, "spec": {**AKS["spec"], "location": "westeurope"}}
    assert "erro" in json.loads(tools.descrever_tipo("x/v1", "Nada"))
    assert "região aprovada" in json.loads(tools.validar_manifestos([errado]))["erro"]
    assert "erro" in json.loads(tools.abrir_pr_gitops([errado], "x"))


def test_agente_tem_so_leitura_e_uma_escrita():
    nomes = {t.__name__ for t in tools.TOOLS}
    assert nomes == {"listar_tipos", "descrever_tipo", "listar_politicas", "validar_manifestos", "abrir_pr_gitops"}


def test_agente_usa_so_tools_e_nao_recebe_skills():
    """Importar o agente exige Postgres; a fiação é conferida no código-fonte."""
    source = (Path(__file__).resolve().parents[1] / "agents" / "adap.py").read_text()
    call = next(
        n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "Agent"
    )
    kwargs = {k.arg: ast.unparse(k.value) for k in call.keywords}
    assert kwargs["tools"] == "list(TOOLS)"
    assert "skills" not in kwargs  # o carregador de skills do Agno executa scripts
