#!/usr/bin/env bash
# Local checks for houseplot: the same checks as .github/workflows/ci.yml. Run before every push;
# exits non-zero if any check fails. Add real checks as the repo grows; never a placeholder that always passes.
set -u
cd "$(dirname "$0")"
PY=${HOUSEPLOT_PY:-python3}          # HOUSEPLOT_PY: a Python with pytest and matplotlib (README, Environment)
[ -x venv/bin/python ] && PY=venv/bin/python
rc=0
echo "== lint (ruff on the Python files changed since origin/main)"
.github/scripts/lint_changed.sh || rc=1
echo "== pytest tests"
"$PY" -m pytest -q -p no:cacheprovider tests || rc=1
[ "$rc" = 0 ] && echo "ci_local.sh (houseplot): OK" || echo "ci_local.sh (houseplot): FAILED" >&2
exit $rc
