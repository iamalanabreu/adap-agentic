# Debt

What was decided but could not be truly validated in this phase. Each item says what is
missing, why it was not done and who unblocks it. Close the item with the PR that resolves it.

| # | Debt | Why it stayed | Who unblocks |
| --- | --- | --- | --- |
| D01 | Real-LLM evals in CI, with more cases and repetitions. **Partial (2026-12-05):** `python -m evals.adap_real` runs 5 scenarios on an OpenAI-compatible gateway (AKS with confirmation, missing data, Redis without a golden path, forbidden region, request to apply directly): 5/5 with `claude-sonnet-5-5` and 5/5 with `gpt-5.2`, one run each, write in simulation. | No `evals` Environment on GitHub; one run does not measure variance. | Owner: `evals` Environment with the key. |
| D02 | Apply the RGDs in `plugins/*/assets/platform/rgd.yaml` to a cluster with kro and ASO. **Partial:** each RGD's templates pass the official ASO v2.23.0 schema and the policies (`tests/test_guard.py`). | No cluster or Azure subscription. | Owner: a test management cluster. |
| D03 | ASO credential per namespace (`serviceoperator.azure.com/credential-from`) and creation of the team namespaces (the instance uses `namespace: <team>`). | Depends on how the platform organizes identities; an operations decision. | Platform team. |
| D04 | Repository with pipeline left ADAP until a declarative GitHub controller exists (e.g. a controller's GitHub provider or a workflow in the GitOps repo); when it exists, its CRDs join the index like ASO's. | A product choice, not a code one. | Owner, with a new ADR. |
| D05 | Real GitOps repository (`GITOPS_REPO`) with Argo CD pointing at `instances/` and a minimum-scope token (`GITOPS_TOKEN`: contents and pull requests write on that repo only). | No GitOps repo and no token; the write runs in simulation. | Owner. |
| D06 | Boot AgentOS with Postgres (`docker compose up`) and talk to `adap` in the UI. | No Docker in this session's cloud environment; importing the agent needs Postgres, so the test checks the wiring in the source. | Any machine with Docker. |
| D07 | Policy values (approved regions, tags, TLS, AKS) are generic and few; cost and size rules are missing. | Public, organization-agnostic repo. | Whoever runs the platform adjusts `platform/policies/`. |
| D08 | Who may ask for what (authorization per team) does not exist yet: any AgentOS user can ask for any `team`. Today the control is the human PR review. | Out of the core's scope; needs the requester's identity (AgentOS JWT) mapped to teams. | Next phase. |
| D09 | Owner to-dos inherited from the base: `main` as default branch, secret scanning with push protection, `ANTHROPIC_API_KEY` secret. | Account without admin permission on the repo. | Owner. |
| D10 | Install `platform/policies/` in the cluster with each policy's `ValidatingAdmissionPolicyBinding`, so the rule blocks again at apply. | No cluster. | Platform team. |
| D11 | The ASO schema leaves fields without `additionalProperties: false`; the guard refuses unknown fields, but does not know which field combinations Azure accepts: business errors only show up when ASO applies. | Limit of the public schema. | Watch in the first cluster (D02). |
