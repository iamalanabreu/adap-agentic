# Índice da caixa de ferramentas

Este indice apresenta os arquivos disponiveis e sua procedencia. Não presume revisao, homologacao ou validade eterna.

| Arquivo | Finalidade | Origem | Status |
|---|---|---|---|
| [SKILL.md](../../SKILL.md) | Contrato operacional e processo | Gerador a partir do blueprint | draft |
| [validacao/CRITERIOS.md](../validation/CRITERIOS.md) | Conferências objetivas | Gerador a partir do blueprint | draft |
| [exemplos/LEIA-ME.md](../../examples/LEIA-ME.md) | Controle de procedencia dos exemplos | Gerador a partir do blueprint | draft |
| [notas.md](../notes.md) | Registro de mudanças e aprendizados reais | Gerador, sem histórico anterior | draft |
| [assets/platform/rgd.yaml](../../assets/platform/rgd.yaml) | kro ResourceGraphDefinition installed in each environment cluster; creates the workload's Kubernetes objects and fixes the security baseline. | Written from the kro v0.10.0 examples (configmap-checksum-restart, webapp) and the Kubernetes v1.37 OpenAPI; checked by kro in a test API server, not in a real cluster. | draft |

Ao atualizar um material, revisar origem/status e atualizar este indice. Aprovacao requer evidência rastreavel.
