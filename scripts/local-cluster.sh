#!/usr/bin/env bash
# A local test cluster for ADAP on your own computer (kind, Docker). Test only: it never touches a
# real cluster, it creates and deletes only the kind cluster named below.
#
#   scripts/local-cluster.sh up       # create or update the cluster (idempotent)
#   scripts/local-cluster.sh status   # golden paths, Applications and instances
#   scripts/local-cluster.sh down     # delete the cluster (asks first; --yes to skip)
#
# `up` installs, in this order: the ASO CRDs (no ASO controller), kro and the four golden paths,
# Argo CD with the workloads AppProject and ApplicationSet pointing at your GitOps repository, the
# CEL policies and their bindings (last), and the read-only account of platform/follow-up/. It writes
# ARGOCD_URL and ARGOCD_TOKEN to a file outside this repository and keeps a port-forward open.
#
# Environment: GITOPS_REPO (owner/name, required by `up`), GITOPS_BASE (default main),
# GITOPS_READ_TOKEN (only for a private repository: read-only, stays in the local cluster),
# ARGOCD_PORT (default 8080), ADAP_CRDS_CACHE (default ~/.cache/adap). Runbook: docs/e2e.md.
set -euo pipefail

CLUSTER=adap-local
KIND_NODE_IMAGE=kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5
KRO_VERSION=v0.10.0
KRO_MANIFEST_SHA256=6ec555646be855c9858781107b77ab462494ee0396c61e3c56dd3a02c5102ec9
ARGOCD_VERSION=v3.6.6
ARGOCD_MANIFEST_SHA256=5c6cc5d6f5ceb096106c593680ef0b99c49e70a0186bc8cd6f8c8ea868025d5e

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PY="${PY:-$ROOT/.venv/bin/python}"
CACHE="${ADAP_CRDS_CACHE:-$HOME/.cache/adap}"
ENV_FILE="$CACHE/local-argocd.env"
PF_PID="$CACHE/local-argocd-port-forward.pid"
PORT="${ARGOCD_PORT:-8080}"
CTX="kind-$CLUSTER"

say() { printf '\n==> %s\n' "$*"; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }
k() { kubectl --context "$CTX" "$@"; }

usage() {
  printf 'usage: %s up | status | down [--yes]\n' "$0" >&2
  exit 2
}

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }

# Download once into the cache and refuse a file whose checksum is not the pinned one.
fetch() {
  local url="$1" sum="$2" dest="$CACHE/$3"
  if [ ! -f "$dest" ] || [ "$(sha256 "$dest")" != "$sum" ]; then
    curl -fsSL "$url" -o "$dest.part"
    [ "$(sha256 "$dest.part")" = "$sum" ] || { rm -f "$dest.part"; die "checksum of $url is not the pinned one"; }
    mv "$dest.part" "$dest"
  fi
  printf '%s' "$dest"
}

need_tools() {
  local missing=()
  for tool in docker kind kubectl curl; do command -v "$tool" >/dev/null || missing+=("$tool"); done
  [ ${#missing[@]} -eq 0 ] || die "missing: ${missing[*]} (install them, then run again; docs/e2e.md lists versions)"
}

need_all() {
  need_tools
  docker info >/dev/null 2>&1 || die "Docker is not running"
  [ -x "$PY" ] || die "no .venv here: run make setup first"
  [ -n "${GITOPS_REPO:-}" ] || die "set GITOPS_REPO=<owner>/<repository> (your GitOps test repository)"
  mkdir -p "$CACHE"
}

create_cluster() {
  say "kind cluster $CLUSTER"
  if kind get clusters 2>/dev/null | grep -qx "$CLUSTER"; then
    echo "already there: reusing it"
  else
    kind create cluster --name "$CLUSTER" --image "$KIND_NODE_IMAGE" --wait 120s
  fi
}

install_crds() {
  say "ASO CRDs (no ASO controller: conversion set to None, test cluster only)"
  "$PY" -m adap.schemas >/dev/null
  "$PY" - <<'EOF' | k apply --server-side --force-conflicts -f - >/dev/null
import json, re, sys, yaml
from adap import schemas
# YAML 1.1 would read field names such as `on` as booleans: only true and false are booleans here.
class Loader(yaml.SafeLoader):
    pass
Loader.yaml_implicit_resolvers = {
    key: [(tag, regex) for tag, regex in value if tag != "tag:yaml.org,2002:bool"]
    for key, value in yaml.SafeLoader.yaml_implicit_resolvers.items()
}
Loader.add_implicit_resolver("tag:yaml.org,2002:bool", re.compile(r"^(?:true|false)$"), list("tf"))
for doc in yaml.load_all(schemas.bundle_path().read_text(), Loader=Loader):
    if doc and doc.get("kind") == "CustomResourceDefinition":
        doc["spec"]["conversion"] = {"strategy": "None"}
        sys.stdout.write("---\n" + json.dumps(doc) + "\n")
EOF
}

# Last, as in platform/workloads/README.md: the workload baseline covers every Deployment, and
# kro's and Argo CD's own do not meet it, so they are installed before it and never updated after.
install_policies() {
  say "CEL policies and their bindings"
  k apply -f "$ROOT/platform/policies/"
  "$PY" -m adap.bindings | k apply --server-side -f -
}

installed() { k -n "$1" get deployment "$2" >/dev/null 2>&1; }

install_kro() {
  say "kro $KRO_VERSION and the golden paths"
  local manifest
  manifest="$(fetch "https://github.com/kubernetes-sigs/kro/releases/download/$KRO_VERSION/kro-core-install-manifests.yaml" "$KRO_MANIFEST_SHA256" "kro-$KRO_VERSION.yaml")"
  if installed kro-system kro; then
    echo "kro already installed: not updated (the baseline would deny its Deployment)"
  else
    k create namespace kro-system --dry-run=client -o yaml | k apply -f -
    k apply --server-side -f "$manifest"
  fi
  k apply -f "$ROOT/platform/workloads/kro-clusterrole.yaml"
  # Test cluster only: kro also reconciles the three ASO golden paths, so it gets their API groups.
  "$PY" - "$ROOT" <<'EOF' | k apply -f -
import sys, glob, yaml
groups = sorted({r["template"]["apiVersion"].split("/")[0]
                 for path in glob.glob(sys.argv[1] + "/plugins/*/assets/platform/rgd.yaml")
                 for r in yaml.safe_load(open(path))["spec"]["resources"]
                 if "/" in r["template"]["apiVersion"] and r["template"]["apiVersion"].split("/")[0].endswith(".azure.com")})
print(yaml.safe_dump({
    "apiVersion": "rbac.authorization.k8s.io/v1", "kind": "ClusterRole",
    "metadata": {"name": "kro:controller:local-golden-paths", "labels": {"rbac.kro.run/aggregate-to-controller": "true"}},
    "rules": [{"apiGroups": ["kro.run"], "resources": ["*"], "verbs": ["*"]},
              {"apiGroups": groups, "resources": ["*"], "verbs": ["*"]}],
}))
EOF
  k -n kro-system rollout status deployment --timeout=300s
  for rgd in "$ROOT"/plugins/*/assets/platform/rgd.yaml; do k apply -f "$rgd"; done
  k wait --for=jsonpath='{.status.state}'=Active resourcegraphdefinitions --all --timeout=300s
}

install_argocd() {
  say "Argo CD $ARGOCD_VERSION"
  local manifest repo="https://github.com/$GITOPS_REPO.git"
  manifest="$(fetch "https://raw.githubusercontent.com/argoproj/argo-cd/$ARGOCD_VERSION/manifests/install.yaml" "$ARGOCD_MANIFEST_SHA256" "argocd-$ARGOCD_VERSION-install.yaml")"
  local first=yes
  if installed argocd argocd-server; then
    first=no
    echo "Argo CD already installed: not updated (the baseline would deny its Deployments)"
  else
    k create namespace argocd --dry-run=client -o yaml | k apply -f -
    k -n argocd apply --server-side --force-conflicts -f "$manifest" >/dev/null
  fi
  # Plain HTTP behind the port-forward (local only), the read-only account and nothing by default.
  k -n argocd patch configmap argocd-cmd-params-cm --type merge -p '{"data":{"server.insecure":"true"}}'
  k -n argocd patch configmap argocd-cm --type merge -p '{"data":{"accounts.adap-reader":"apiKey","timeout.reconciliation":"30s"}}'
  k -n argocd patch configmap argocd-rbac-cm --type merge \
    -p '{"data":{"policy.default":"","policy.csv":"p, adap-reader, applications, get, workloads/*, allow\n"}}'
  if [ -n "${GITOPS_READ_TOKEN:-}" ]; then
    # The token goes from the environment to the cluster through stdin, never to a file or an argument.
    REPO="$repo" "$PY" - <<'EOF' | k apply -f -
import os, yaml
print(yaml.safe_dump({
    "apiVersion": "v1", "kind": "Secret",
    "metadata": {"name": "gitops-repository", "namespace": "argocd",
                 "labels": {"argocd.argoproj.io/secret-type": "repository"}},
    "stringData": {"type": "git", "url": os.environ["REPO"], "username": "x-access-token",
                   "password": os.environ["GITOPS_READ_TOKEN"]},
}))
EOF
  fi
  # The repository's AppProject and ApplicationSet, pointed at your repository and at this cluster.
  sed -e "s#https://github.com/my-org/gitops.git#$repo#g" -e "s#aks-example-dev#in-cluster#g" \
    -e "s#revision: main#revision: ${GITOPS_BASE:-main}#; s#targetRevision: main#targetRevision: ${GITOPS_BASE:-main}#" \
    "$ROOT/platform/workloads/applicationset.yaml" | k apply -f -
  # The new settings are read at start: restart only on the first install, before the policies.
  [ "$first" = no ] || k -n argocd rollout restart deployment argocd-server
  for d in argocd-server argocd-repo-server argocd-applicationset-controller; do
    k -n argocd rollout status "deployment/$d" --timeout=300s
  done
  k -n argocd rollout status statefulset/argocd-application-controller --timeout=300s
}

port_forward() {
  if [ -f "$PF_PID" ] && kill -0 "$(cat "$PF_PID")" 2>/dev/null; then return; fi
  nohup kubectl --context "$CTX" -n argocd port-forward svc/argocd-server "$PORT:80" \
    >"$CACHE/local-argocd-port-forward.log" 2>&1 &
  echo $! >"$PF_PID"
  for _ in $(seq 1 30); do curl -sf "http://127.0.0.1:$PORT/healthz" >/dev/null && return; sleep 2; done
  die "Argo CD did not answer on 127.0.0.1:$PORT (log: $CACHE/local-argocd-port-forward.log)"
}

reader_token() {
  say "read-only token for the agent"
  port_forward
  local password
  password="$(k -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d)"
  umask 077
  ARGOCD_URL="http://127.0.0.1:$PORT" ADMIN_PASSWORD="$password" "$PY" - >"$ENV_FILE" <<'EOF'
import json, os, urllib.request
url = os.environ["ARGOCD_URL"]
def post(path, body, token=None):
    request = urllib.request.Request(url + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    if token:
        request.add_header("Authorization", "Bearer " + token)
    return json.load(urllib.request.urlopen(request, timeout=30))["token"]
admin = post("/api/v1/session", {"username": "admin", "password": os.environ["ADMIN_PASSWORD"]})
reader = post("/api/v1/account/adap-reader/token", {"id": "adap-local"}, admin)
print(f"ARGOCD_URL={url}\nARGOCD_TOKEN={reader}")
EOF
  echo "written to $ENV_FILE (mode 600; never copy it into the repository)"
}

up() {
  need_all
  cd "$ROOT"  # the inline Python imports adap from the repository
  create_cluster
  install_crds
  install_kro
  install_argocd
  install_policies
  reader_token
  status
  cat <<EOF

Ready. Next (docs/e2e.md, "Quick start", level 3):
  set -a; . "$ENV_FILE"; set +a    # ARGOCD_URL and ARGOCD_TOKEN for AgentOS
  run AgentOS on this computer (section 1) and ask for a Workload; approve, merge it on GitHub,
  then ask where the request is.
EOF
}

status() {
  need_tools
  kind get clusters 2>/dev/null | grep -qx "$CLUSTER" || { echo "no cluster $CLUSTER: run make cluster-up"; return 0; }
  say "golden paths"
  k get resourcegraphdefinitions
  say "Argo CD Applications"
  k -n argocd get applications 2>/dev/null || true
  say "Workload instances"
  k get workloads --all-namespaces 2>/dev/null || true
  if [ -f "$PF_PID" ] && kill -0 "$(cat "$PF_PID")" 2>/dev/null; then
    echo; echo "Argo CD: http://127.0.0.1:$PORT (port-forward $(cat "$PF_PID"))"
  else
    echo; echo "Argo CD port-forward is not running: run make cluster-up again"
  fi
}

down() {
  local answer=""
  if [ "${1:-}" != "--yes" ]; then
    printf 'Delete the kind cluster %s and everything in it? [y/N] ' "$CLUSTER"
    read -r answer || true
    [ "$answer" = "y" ] || [ "$answer" = "Y" ] || die "nothing deleted"
  fi
  if [ -f "$PF_PID" ]; then kill "$(cat "$PF_PID")" 2>/dev/null || true; rm -f "$PF_PID"; fi
  kind delete cluster --name "$CLUSTER"
  rm -f "$ENV_FILE"
  echo "deleted; make cluster-up creates it again"
}

case "${1:-}" in
  up) up ;;
  status) status ;;
  down) down "${2:-}" ;;
  *) usage ;;
esac
