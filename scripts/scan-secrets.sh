#!/usr/bin/env bash
# Scans for secrets (gitleaks) in the commits a push would send: those not yet on any remote.
# Runs from the pre-commit pre-push hook, which puts gitleaks on the PATH.
set -euo pipefail
exec gitleaks git --redact --verbose --log-opts="${PRE_COMMIT_TO_REF:-HEAD} --not --remotes" .
