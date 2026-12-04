#!/usr/bin/env bash
# Procura segredos (gitleaks) nos commits que um push enviaria: os que ainda não estão em nenhum remoto.
# Roda pelo hook de pre-push do pre-commit, que coloca o gitleaks no PATH.
set -euo pipefail
exec gitleaks git --redact --verbose --log-opts="${PRE_COMMIT_TO_REF:-HEAD} --not --remotes" .
