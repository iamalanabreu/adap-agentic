# Índice da caixa de ferramentas

Este indice apresenta os arquivos disponiveis e sua procedencia. Não presume revisao, homologacao ou validade eterna.

| Arquivo | Finalidade | Origem | Status |
|---|---|---|---|
| [SKILL.md](../../SKILL.md) | Contrato operacional e processo | Gerador a partir do blueprint | draft |
| [validacao/CRITERIOS.md](../validation/CRITERIOS.md) | Conferências objetivas | Gerador a partir do blueprint | draft |
| [exemplos/LEIA-ME.md](../../examples/LEIA-ME.md) | Controle de procedencia dos exemplos | Gerador a partir do blueprint | draft |
| [notas.md](../notes.md) | Registro de mudanças e aprendizados reais | Gerador, sem histórico anterior | draft |
| [assets/demand.yaml](../../assets/demand.yaml) | Tipo de demanda como dado: schema fechado de entrada e arquivos de saída; lido pelo núcleo adap/catalog.py. | Criado para o ADAP v0.1.0; valores de região, SKU e limites são padrões genéricos a ajustar por quem opera a plataforma. | draft |
| [assets/instance.yaml](../../assets/instance.yaml) | Template da instância kro que o PR GitOps grava (string.Template, só variáveis validadas pelo schema). | Criado para o ADAP v0.1.0. | draft |
| [assets/platform/rgd.yaml](../../assets/platform/rgd.yaml) | ResourceGraphDefinition do kro instalada pelo time de plataforma; compõe os recursos ASO e fixa os guardrails. | Escrito a partir dos samples oficiais do Azure Service Operator e da documentação do kro; não aplicado em cluster real. | draft |

Ao atualizar um material, revisar origem/status e atualizar este indice. Aprovacao requer evidência rastreavel.
