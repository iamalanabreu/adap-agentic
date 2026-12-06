#!/usr/bin/env bash
# Identity gate: every commit needs author AND committer with the noreply email below.
# The noreply@github.com committer (commit made in the GitHub web UI) is accepted only as committer.
# Usage: check-commit-identity.sh [git rev-list args]
#   no arguments: commits not yet published to any remote (what a push would send)
#   in CI: check-commit-identity.sh BASE..HEAD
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
  echo "Blocked: use author and committer <${ALLOWED}>. Fix with:" >&2
  echo "  git config user.name iamalanabreu && git config user.email ${ALLOWED}" >&2
  echo "  git rebase -r <base> --exec 'git commit --amend --no-edit --reset-author'" >&2
  exit 1
fi
echo "Commit identity ok ($(wc -w <<<"${commits}") commit(s) checked)."
