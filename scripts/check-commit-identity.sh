#!/usr/bin/env bash
# Gate de identidade: todo commit precisa de autor E committer com o e-mail noreply abaixo.
# O committer noreply@github.com (commit feito pela interface do GitHub) é aceito só como committer.
# Uso: check-commit-identity.sh [args do git rev-list]
#   sem argumentos: commits ainda não publicados em nenhum remoto (o que um push enviaria)
#   na CI: check-commit-identity.sh BASE..HEAD
set -euo pipefail

ALLOWED="317375711+iamalanabreu@users.noreply.github.com"
WEB_COMMITTER="noreply@github.com"

if [[ $# -eq 0 ]]; then
  set -- "${PRE_COMMIT_TO_REF:-HEAD}" --not --remotes
fi

commits="$(git rev-list "$@")"
bad=0
for sha in ${commits}; do
  read -r author committer < <(git log -1 --format='%ae %ce' "${sha}")
  if [[ "${author}" != "${ALLOWED}" ]] || [[ "${committer}" != "${ALLOWED}" && "${committer}" != "${WEB_COMMITTER}" ]]; then
    echo "commit ${sha:0:12}: autor <${author}> committer <${committer}>" >&2
    bad=1
  fi
done

if [[ ${bad} -ne 0 ]]; then
  echo "Bloqueado: use autor e committer <${ALLOWED}>. Corrija com:" >&2
  echo "  git config user.name iamalanabreu && git config user.email ${ALLOWED}" >&2
  echo "  git rebase -r <base> --exec 'git commit --amend --no-edit --reset-author'" >&2
  exit 1
fi
echo "Identidade de commit ok ($(wc -w <<<"${commits}") commit(s) checado(s))."
