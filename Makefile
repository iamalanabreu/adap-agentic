# Local workflow: `make help`. Everything runs from the repo's own .venv; no activation needed.
# Offline checks need no model key and no network (except `crds`, which downloads the pinned ASO CRDs once).

VENV := $(CURDIR)/.venv
export VIRTUAL_ENV := $(VENV)
export PATH := $(VENV)/bin:$(PATH)
PY := $(VENV)/bin/python
CONTEXT := .agents/skills/project-context-architect/scripts/context.py

.DEFAULT_GOAL := help
.PHONY: help setup hooks crds format lint test context security verify up health smoke logs down reset-db evals cluster-up cluster-status cluster-down

help: ## List the targets
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  %-14s %s\n", $$1, $$2}'

setup: ## Create .venv (Python 3.14, uv), install deps, git hooks and the ASO CRDs
	env -u VIRTUAL_ENV ./scripts/venv_setup.sh
	$(MAKE) hooks crds

hooks: ## Install the pre-push gates (gitleaks + commit identity)
	pre-commit install --hook-type pre-push

crds: ## Download the pinned ASO CRDs (sha256 checked) so tests run against the real schema
	$(PY) -m adap.schemas

format: ## Format and sort imports
	./scripts/format.sh

lint: ## ruff format check, ruff check, mypy (same as CI)
	./scripts/validate.sh

test: ## Deterministic tests: guard, policies, GitOps PR, docs tool, agent tools, identity gate
	$(PY) -m pytest -q tests

context: ## Validate docs/context/adap against its spec
	$(PY) $(CONTEXT) validate --spec docs/context/adap/context.json --root .

security: ## gitleaks and commit identity on the commits a push would send
	pre-commit run --hook-stage pre-push --all-files

verify: lint test context security ## Every offline check CI runs
	git diff --check

up: ## Boot AgentOS + Postgres (Docker) and wait for /health
	@test -f .env || { cp example.env .env; echo "Created .env from example.env: fill in the model key, then run make up again."; exit 1; }
	docker compose up -d --build
	@for i in $$(seq 1 60); do curl -sf http://localhost:8000/health >/dev/null && { echo "AgentOS is up: http://localhost:8000"; exit 0; }; sleep 2; done; \
	 echo "AgentOS did not answer /health in 120 s; run make logs"; exit 1

health: ## Check the running AgentOS
	curl -sSf http://localhost:8000/health && echo

smoke: ## MCP handshake against the running AgentOS (no model call)
	./scripts/mcp_check.sh

logs: ## Follow the AgentOS logs
	docker compose logs -f agentos-api

down: ## Stop the containers (keeps the database)
	docker compose down

reset-db: ## Stop the containers and DELETE the local database volume
	docker compose down --volumes

cluster-up: ## Local kind cluster: policies, kro + golden paths, Argo CD, read-only token (needs GITOPS_REPO)
	./scripts/local-cluster.sh up

cluster-status: ## Golden paths, Argo CD Applications and Workload instances of the local cluster
	./scripts/local-cluster.sh status

cluster-down: ## DELETE the local kind cluster adap-local (asks first)
	./scripts/local-cluster.sh down

evals: ## Real-LLM scenarios for the adap agent (needs ADAP_EVAL_API_KEY, ADAP_EVAL_BASE_URL, ADAP_EVAL_MODEL)
	@test -n "$$ADAP_EVAL_API_KEY" -a -n "$$ADAP_EVAL_BASE_URL" -a -n "$$ADAP_EVAL_MODEL" || \
	 { echo "Set ADAP_EVAL_API_KEY, ADAP_EVAL_BASE_URL and ADAP_EVAL_MODEL in your shell (never in a file)."; exit 1; }
	$(PY) -m evals.adap_real
