#!/usr/bin/env bash
# ruff check on bug-level rules only (E9,F: syntax errors, undefined names, unused imports and variables,
# redefinitions; style rules such as E4/E7 are left out on purpose; pinned here, no config file read, so CI and n check the same; never reformats) on the
# Python files the commits since BASE change. Default BASE: origin/main (before a push: exactly what goes up).
# CI passes the previous commit of the push. Other people's uncommitted files are never linted.
#   .github/scripts/lint_changed.sh [BASE]
# Exit: 0 clean or nothing to check, 1 findings, 2 ruff not available (fails loudly, never "ok").
set -euo pipefail
cd "$(git rev-parse --show-toplevel)"
base="${1:-origin/main}"
if ! git rev-parse -q --verify "${base}^{commit}" >/dev/null; then
    base=$(git rev-list --max-parents=0 HEAD | tail -1)      # first push of a new repo: lint from the root commit
fi
files=()
while IFS= read -r f; do [ -f "$f" ] && files+=("$f"); done < <(git diff --name-only --diff-filter=ACMR "$base"...HEAD -- '*.py')
if [ ${#files[@]} -eq 0 ]; then echo "lint: no changed Python files since ${base:0:12}"; exit 0; fi
ver=$(sed -n 's/^ruff==//p' requirements-ci.txt 2>/dev/null | head -1)
if command -v ruff >/dev/null 2>&1; then R=(ruff)
elif command -v uvx >/dev/null 2>&1; then R=(uvx "ruff${ver:+@$ver}")
else echo "lint: ruff NOT available (neither ruff nor uvx): ${#files[@]} files NOT checked" >&2; exit 2; fi
echo "lint: ruff check on ${#files[@]} changed Python file(s) since ${base:0:12}"
"${R[@]}" check --isolated --select E9,F --no-fix --output-format=concise "${files[@]}"
