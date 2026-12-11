#!/usr/bin/env bash
# Prepares a fresh clone for coding with Claude Code. Idempotent: safe to run again.
#   1. venv with dev dependencies (graphify, projectmem, pre-commit, pytest)
#   2. project marketplaces and plugins (declared in .claude/settings.json)
#   3. git hooks: gitleaks + identity gate (pre-push), graphify and projectmem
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
  command -v "${cmd}" >/dev/null || { echo "'${cmd}' is missing from PATH. Install it and run again." >&2; exit 1; }
done

# Identity gate: fail before installing anything if the clone does not have the right identity.
if [[ "$(git config user.email || true)" != "${GATE_EMAIL}" ]]; then
  echo "Wrong commit identity. Run, inside the repo:" >&2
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
echo "Done. Check with: claude plugin list | grep -A2 'Scope: project'"
