# plugins/

Uma pasta por capacidade do ADAP, como no Backstage, só que sem portal.

- **Entra:** pastas geradas pela agent-folder-architect no layout `hermes`: `SKILL.md` (guia e guardrails que o agente lê com `descrever_demanda`), `assets/demand.yaml` (schema fechado e saídas), `assets/instance.yaml` (instância kro gravada no PR) e `assets/platform/rgd.yaml` (RGD do kro com os recursos ASO, instalada pelo time de plataforma). O blueprint de cada uma fica em `.blueprints/<slug>.json`.
- **Não entra:** código Python (o núcleo é `adap/`), skills de desenvolvimento (`.agents/skills/`), valores de uma organização real.

## Criar ou mudar uma capacidade

```sh
A=.agents/skills/agent-folder-architect/scripts/architect.py
python3 $A create   --spec plugins/.blueprints/<slug>.json --root plugins --layout hermes          # revise o plano
python3 $A create   --spec plugins/.blueprints/<slug>.json --root plugins --layout hermes --apply
python3 $A validate --spec plugins/.blueprints/<slug>.json --folder plugins/<slug> --layout hermes
```

Para mudar uma pasta que já existe, use `evolve-plan` e `evolve-apply`. O teste
`tests/test_catalog.py` carrega todos os plugins, renderiza o exemplo de cada um, confere
que a instância usa exatamente os campos da RGD e valida cada pasta contra o blueprint.

| Plugin | Demanda | Saída |
| --- | --- | --- |
| `recurso-storage` | Storage Account (recurso cloud) | `StorageAccountRequest` → ResourceGroup + StorageAccount (ASO) |
| `cluster-aks` | Cluster AKS | `AksCluster` → ResourceGroup + ManagedCluster (ASO) |
| `servico-apim` | API Management | `ApimService` → ResourceGroup + Service (ASO) |
| `repo-pipeline` | Repositório com pipeline | `RepoPipeline` (sem RGD ainda, veja [débito D04](../docs/debito.md)) |
