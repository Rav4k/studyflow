#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONUTF8=1
exec python scripts/smoke.py "${1:-http://127.0.0.1:8000}"
