#!/usr/bin/env bash
# verify.sh — single verification entry point for this repository.
#
# Evergreen behaviour:
#   * Runs ONLY checks actually available in the repository.
#   * Order: format check -> lint -> static analysis/types -> unit tests ->
#     integration tests -> build.
#   * Stops on first failure; never masks failures; exits non-zero on failure.
#   * Never mutates source (check-only); no auto-fixes in the default path.
#
# Generated repositories: scaffold.py tailors the TODO sections below to the
# detected stack and deletes stages that don't apply. Keep output readable for
# humans AND agents.

set -uo pipefail

pass=0
fail=0
skip=0

run_stage() {
  local name="$1"; shift
  echo ""
  echo "==> [$name]"
  if "$@"; then
    echo "    [PASS] $name"
    pass=$((pass + 1))
  else
    echo "    [FAIL] $name (exit $?)"
    fail=$((fail + 1))
  fi
}

echo "Repository verification — $(date -u '+%Y-%m-%dT%H:%M:%SZ')"

# ---------------------------------------------------------------------------
# Python stack (pytest etc.) — active only in repos that have the tooling.
# This framework repo itself uses this stage; see docs/TESTING.md.
# ---------------------------------------------------------------------------
if [ -f "pyproject.toml" ] || [ -f "setup.cfg" ] || [ -f "requirements-dev.txt" ] || [ -f "requirements.txt" ]; then

  command -v ruff   >/dev/null 2>&1 && run_stage "lint (ruff)"        ruff check .
  command -v flake8 >/dev/null 2>&1 && run_stage "lint (flake8)"      flake8 .
  command -v mypy   >/dev/null 2>&1 && run_stage "types (mypy)"       mypy .

  if command -v pytest >/dev/null 2>&1; then
    run_stage "tests (pytest)" pytest -q
  elif [ -f "manage.py" ] && command -v python >/dev/null 2>&1; then
    run_stage "tests (django)" python manage.py test
  else
    echo "==> [tests] SKIPPED — no test runner found"
    skip=$((skip + 1))
  fi
fi

# ---------------------------------------------------------------------------
# Node / TypeScript stack
# ---------------------------------------------------------------------------
if [ -f "package.json" ]; then
  if command -v npm >/dev/null 2>&1; then
    if npx --no-install eslint --version >/dev/null 2>&1; then
      run_stage "lint (eslint)" npx --no-install eslint .
    fi
    if npx --no-install tsc --version >/dev/null 2>&1; then
      run_stage "types (tsc)" npx --no-install tsc --noEmit
    fi
    if npx --no-install jest --version >/dev/null 2>&1; then
      run_stage "tests (jest)" npx --no-install jest --ci
    elif npx --no-install vitest --version >/dev/null 2>&1; then
      run_stage "tests (vitest)" npx --no-install vitest run
    elif grep -q '"test"' package.json 2>/dev/null; then
      run_stage "tests (npm test)" npm test --silent
    fi
  fi
fi

# ---------------------------------------------------------------------------
# PHP / Laravel stack
# ---------------------------------------------------------------------------
if [ -f "composer.json" ]; then
  command -v composer >/dev/null 2>&1 && [ -f "vendor/bin/pint" ] && \
    run_stage "style (pint)" vendor/bin/pint --test
  command -v composer >/dev/null 2>&1 && [ -f "artisan" ] && \
    run_stage "tests (phpunit)" php artisan test
fi

# ---------------------------------------------------------------------------
# Rust stack
# ---------------------------------------------------------------------------
if [ -f "Cargo.toml" ]; then
  command -v cargo >/dev/null 2>&1 && {
    run_stage "fmt (cargo)"  cargo fmt --check
    run_stage "lint (clippy)" cargo clippy --quiet
    run_stage "tests (cargo)" cargo test --quiet
  }
fi

# ---------------------------------------------------------------------------
# Build stage — only when a build script actually exists.
# ---------------------------------------------------------------------------
[ -f "package.json" ] && grep -q '"build"' package.json 2>/dev/null && \
  run_stage "build (npm)" npm run build --silent

# ---------------------------------------------------------------------------
# Summary — failures are always fatal to the exit code. Never mask.
# ---------------------------------------------------------------------------
echo ""
echo "Verification summary: $pass passed, $fail failed, $skip skipped"

if [ "$fail" -gt 0 ]; then
  echo "RESULT: FAILURE"
  exit 1
fi

if [ "$pass" -eq 0 ]; then
  echo "RESULT: NOTHING RAN — no known checks found. Add real commands or mark TODO: DEFINE."
  exit 2
fi

echo "RESULT: PASS"
exit 0
