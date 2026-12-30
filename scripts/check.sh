#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ -d .venv/Scripts ]]; then
  export PATH="$PWD/.venv/Scripts:$PATH"
elif [[ -d .venv/bin ]]; then
  export PATH="$PWD/.venv/bin:$PATH"
fi

echo '1. Ruff'
ruff check .
ruff format --check .
echo '2. ESLint, Prettier, TypeScript'
(cd frontend && npm run lint && npm run format:check && npx tsc --noEmit)
echo '3. Backend'
python -m coverage run --source=backend --omit='*/tests/*' -m pytest -q -o addopts= --no-header
python -m coverage report --fail-under=85
echo '4. Frontend'
(cd frontend && npm test && npm run build)
echo '5. Contract'
python -m pytest backend/tests/test_contract.py -q -o addopts=
echo '6. OpenAPI'
python -m openapi_spec_validator docs/openapi.json
echo '=== ALL CHECKS PASSED ==='
