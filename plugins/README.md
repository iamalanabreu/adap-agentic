# plugins/

Caminhos dourados opcionais do ADAP ([ADR-0002](../docs/adr/0002-trava-por-politica-na-saida.md)).
O agente atende qualquer recurso que o Azure Service Operator suporta; um plugin só existe para
pedidos frequentes em que a plataforma quer fixar uma receita.

- **Entra:** pastas geradas pela agent-folder-architect no layout `hermes`: `SKILL.md` (guia que o agente lê com `descrever_tipo`) e `assets/platform/rgd.yaml` (RGD do kro que cria um tipo simples, como `AksCluster`, e o transforma nos recursos ASO com os padrões fixos). O blueprint de cada uma fica em `.blueprints/<slug>.json`.
- **Não entra:** schema escrito à mão, regras que valem para todos (vão em `platform/policies/`), código Python, valores de uma organização real.

## Criar ou mudar um caminho dourado

```sh
A=.agents/skills/agent-folder-architect/scripts/architect.py
python3 $A create   --spec plugins/.blueprints/<slug>.json --root plugins --layout hermes          # revise o plano
python3 $A create   --spec plugins/.blueprints/<slug>.json --root plugins --layout hermes --apply
python3 $A validate --spec plugins/.blueprints/<slug>.json --folder plugins/<slug> --layout hermes
```

Para mudar uma pasta existente, use `evolve-plan` e `evolve-apply`. `tests/test_guard.py`
valida cada pasta contra o blueprint e, com os CRDs do ASO baixados, confere os templates
de cada RGD contra o schema oficial e as políticas.

| Plugin | Tipo kro | Recursos ASO |
| --- | --- | --- |
| `recurso-storage` | `StorageAccountRequest` | ResourceGroup + StorageAccount |
| `cluster-aks` | `AksCluster` | ResourceGroup + ManagedCluster |
| `servico-apim` | `ApimService` | ResourceGroup + Service |
