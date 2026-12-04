#!/usr/bin/env bash
# Prepara um clone novo para codar com Claude Code. Idempotente: pode rodar de novo.
#   1. venv com dependências de dev (graphify, projectmem, pre-commit, pytest)
#   2. marketplaces e plugins do projeto (declarados em .claude/settings.json)
#   3. git hooks: gitleaks + gate de identidade (pre-push), graphify e projectmem
# Uso: ./scripts/setup-claude.sh
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"

MARKETPLACES=(
  anthropics/claude-plugins-official
  DietrichGebert/ponytail
  alirezarezvani/claude-skills
)
PLUGINS=(
  superpowers@claude-plugins-official
  ponytail@ponytail
  pw@claude-code-skills
  karpathy-coder@claude-code-skills
  grill-me@claude-code-skills
)
GATE_EMAIL="317375711+iamalanabreu@users.noreply.github.com"

for cmd in uv git claude; do
  command -v "${cmd}" >/dev/null || { echo "Falta '${cmd}' no PATH. Instale e rode de novo." >&2; exit 1; }
done

# Gate de identidade: falha antes de qualquer instalação se o clone não tiver a identidade certa.
if [[ "$(git config user.email || true)" != "${GATE_EMAIL}" ]]; then
  echo "Identidade de commit errada. Rode, dentro do repo:" >&2
  echo "  git config user.name iamalanabreu && git config user.email ${GATE_EMAIL}" >&2
  exit 1
fi

env -u VIRTUAL_ENV ./scripts/venv_setup.sh
BIN="${REPO_ROOT}/.venv/bin"

for m in "${MARKETPLACES[@]}"; do claude plugin marketplace add "${m}" --scope project; done
for p in "${PLUGINS[@]}"; do claude plugin install "${p}" --scope project; done

"${BIN}/pre-commit" install --hook-type pre-push
"${BIN}/pjm" hooks install
"${BIN}/graphify" hook install
"${BIN}/graphify" update .

echo
echo "Pronto. Confira com: claude plugin list | grep -A2 'Scope: project'"
