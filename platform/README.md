# platform/

Platform rules that apply to everything ADAP proposes ([ADR-0002](../docs/adr/0002-policy-lock-at-output.md)).

- **In:** `crds.lock.json` (pinned version and sha256 of the Azure Service Operator CRDs used as schema) and `policies/` (CEL rules in the `ValidatingAdmissionPolicy` format).
- **Out:** hand-written schema per resource, code, secrets.
- **How:** the write tool (`adap/guard.py`) evaluates these policies before opening the PR; the platform team installs the same files in the cluster to block again at apply. A new policy needs a passing case and a failing case in `tests/test_guard.py`.
- **CRDs:** `python -m adap.schemas` downloads and checks the lock's file into `~/.cache/adap` (or `ADAP_CRDS_CACHE`).
