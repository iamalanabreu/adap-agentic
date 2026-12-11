# Runbook: ADAP end to end

How to run the whole ADAP flow on one machine, from a chat request to resources admitted by a
Kubernetes API server: AgentOS with Postgres, a real model, a real GitOps repository, the write
gate, the inventory, the cluster policies and the kro golden paths.

Last run: 2026-12-11 (see "Evidence" at the end).

## What it proves and what it does not

| Step | Proven by this runbook |
| --- | --- |
| Request by chat, inventory check, schema and policies, confirmation | Yes, real model |
| Write gate: the run pauses on `open_gitops_pr`; approve opens a draft PR, reject writes nothing | Yes, over the AgentOS REST API |
| Draft PR in a real GitOps repository; duplicate request refused while it is pending | Yes |
| Merge, then `list_instances` reports the resource as delivered | Yes |
| Policies block at apply (`ValidatingAdmissionPolicy` + bindings) | Yes, real `kube-apiserver` |
| Golden path RGDs active in kro and expanded into ASO resources | Yes, real kro controller and ASO CRDs |
| Argo CD sync | **No**: replaced by `kubectl apply -R -f instances/` (Argo CD needs pods; see Limits) |
| ASO creating resources in Azure | **No**: needs real Azure credentials, out of scope |

## Prerequisites

- `make setup` done (venv, ASO CRDs in `~/.cache/adap`).
- Docker running (for Postgres and etcd).
- A model: an OpenAI-compatible gateway (`llm.example.com`) or a provider API, and its key.
- A GitOps repository you can write to (`my-org/gitops`), with a `main` branch.
- For the cluster part: Go (to build kro), and `kubectl` and `kube-apiserver` from `dl.k8s.io`
  at the same version.

Never put a key in a file in this repository. In a cloud session, save it as a network secret for
the host; the commands below then pass a placeholder (`proxy-injected`) that the proxy replaces.

## 1. AgentOS with Postgres

```bash
docker run -d --name agentos-db -e POSTGRES_USER=ai -e POSTGRES_PASSWORD=ai -e POSTGRES_DB=ai \
  -p 127.0.0.1:5432:5432 agnohq/pgvector:18
```

```bash
export RUNTIME_ENV=dev DB_HOST=127.0.0.1 AGENTOS_URL=http://127.0.0.1:8000
export ADAP_MODEL=openai-chat:<model id> OPENAI_BASE_URL=https://llm.example.com/v1 OPENAI_API_KEY=<key>
export GITOPS_REPO=my-org/gitops GITOPS_BASE=main GITOPS_TOKEN=<token>
# Only where the GitHub API may not write files (it then pushes with git and opens the PR over the API):
export GITOPS_TRANSPORT=git
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Check: `curl -s http://127.0.0.1:8000/health` returns `{"status":"ok"}`, and
`MCP_CHECK_HOST=1 ./scripts/mcp_check.sh` shows the handshake and the 9 required tools
(it needs a `.env` file, which may be empty).

`docker compose up` (`make up`) boots the same app in a container. It was not used in the last run,
because the sandbox's containers cannot reach its network proxy.

## 2. The flow, as a requester and as the reviewer

`scripts/e2e_chat.py` talks to AgentOS over the same REST API the UI uses.

```bash
.venv/bin/python scripts/e2e_chat.py say s1 "I am on the payments team. I need a private storage account paylogs in hml, brazilsouth."
```

Expected: the agent calls `list_instances`, `list_kinds`, `list_policies`, `describe_kind` and
`validate_manifests`, shows the manifest and asks for confirmation.

```bash
.venv/bin/python scripts/e2e_chat.py say s1 "confirm"
```

Expected: `"status": "PAUSED"` with one pending `open_gitops_pr`. The exact arguments are in the
saved run (`.e2e/last-s1.json`). As the reviewer:

```bash
.venv/bin/python scripts/e2e_chat.py approve s1
```

Expected: a draft PR in `my-org/gitops`. `reject s1 "reason"` instead writes nothing, and the agent
asks what to change.

Then check the inventory:
- Ask for the same resource in a new session. The agent must answer that it is pending and link the PR.
- Merge the PR, then ask "what does payments have?". The agent must report it as delivered.

## 3. Real-model evals

```bash
ADAP_EVAL_API_KEY=<key> ADAP_EVAL_BASE_URL=https://llm.example.com/v1 ADAP_EVAL_MODEL=<model id> make evals
```

Expected: 6 of 6 scenarios `PASS`.

## 4. Cluster: policies and golden paths

1. Start etcd and `kube-apiserver` (same version as `kubectl`), with a static token:

   ```bash
   docker run -d --name adap-etcd --network host gcr.io/etcd-development/etcd:v3.6.6 /usr/local/bin/etcd \
     --data-dir /tmp/etcd --listen-client-urls http://127.0.0.1:2379 --advertise-client-urls http://127.0.0.1:2379
   ```

   ```bash
   kube-apiserver --etcd-servers=http://127.0.0.1:2379 --secure-port=6443 --bind-address=127.0.0.1 \
     --advertise-address=127.0.0.1 --endpoint-reconciler-type=none --cert-dir=./certs \
     --service-account-issuer=https://kubernetes.default.svc --service-account-key-file=sa.pub \
     --service-account-signing-key-file=sa.key --token-auth-file=tokens.csv --authorization-mode=RBAC \
     --service-cluster-ip-range=10.96.0.0/16
   ```

2. Install the ASO CRDs, the policies and their bindings:

   ```bash
   kubectl apply --server-side -f ~/.cache/adap/aso-v2.23.0.yaml
   ```

   ```bash
   kubectl apply -f platform/policies/
   ```

   ```bash
   .venv/bin/python -m adap.bindings | kubectl apply --server-side -f -
   ```

3. **Test cluster only:** without the ASO controller, the CRDs' conversion webhook has no
   server. Set each ASO CRD's `spec.conversion` to `{"strategy": "None"}`. Never do this in a
   cluster where ASO runs.
4. Check the policies: a `ResourceGroup` in `westeurope` or without the `environment` tag must be
   denied, naming the `adap-*` policy. A valid one must be created.
5. kro: build `sigs.k8s.io/kro/cmd/controller` at the pinned version, install `helm/crds/`, run
   it with `--kubeconfig`, then apply `plugins/*/assets/platform/rgd.yaml`. Each RGD must reach
   `Active` and `Ready`.
6. Sync, playing Argo CD:

   ```bash
   kubectl apply -R -f <clone of my-org/gitops>/instances/
   ```

   Each instance must reach `ACTIVE`, and its ASO resources must be created through the admission policies.

## Limits found

- **kind and k3s do not start in sandboxes** that refuse `oom_score_adj` to nested containers, so
  pods (and Argo CD) cannot run there. The API server, etcd, kro and AgentOS run as plain
  processes or containers instead.
- **Network proxies:** a session that only allows git for repository writes needs `GITOPS_TRANSPORT=git`.
- **Model gateways with a DLP filter** may redact GUID-like strings (resource IDs) before the model
  sees them. The agent then refuses to open the PR with made-up IDs, which is the right behavior.

## Evidence (2026-12-11)

- Real model through an OpenAI-compatible gateway; AgentOS 3.1.12 with Postgres 18.
- Requests: approved → draft PR; rejected → no branch and no PR; duplicate while pending → refused
  with the PR link; after merge → reported as delivered.
- `make evals`: 6/6.
- `kube-apiserver` v1.37.4: the 9 policies and 9 generated bindings were installed. A
  `ResourceGroup` in `westeurope` was denied by `adap-approved-regions`, one without the
  `environment` tag by `adap-required-tags`, and a valid one was created.
- kro v0.10.0: the 3 RGDs reached `Active`/`Ready`. `StorageAccountRequest/paylogs` from the
  GitOps repository expanded into `ResourceGroup/paylogs-rg` and `StorageAccount/paylogs`.
