# platform/

Regras da plataforma que valem para tudo o que o ADAP propõe ([ADR-0002](../docs/adr/0002-trava-por-politica-na-saida.md)).

- **Entra:** `crds.lock.json` (versão fixa e sha256 dos CRDs do Azure Service Operator usados como schema) e `policies/` (regras CEL no formato `ValidatingAdmissionPolicy`).
- **Não entra:** schema escrito à mão por recurso, código, segredos.
- **Como:** a ferramenta de escrita (`adap/guard.py`) avalia estas políticas antes de abrir o PR; o time de plataforma instala os mesmos arquivos no cluster para barrar de novo na aplicação. Política nova precisa de caso que passa e caso que falha em `tests/test_guard.py`.
- **CRDs:** `python -m adap.schemas` baixa e confere o arquivo do lock para `~/.cache/adap` (ou `ADAP_CRDS_CACHE`).
