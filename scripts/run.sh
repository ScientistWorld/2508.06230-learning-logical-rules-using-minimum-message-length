#!/bin/bash
# Job entry point: reproduce the reference end to end, then run the
# hardening check (variants and shortcuts through the hidden test).
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"
echo "[run] start $(date) cpus=$(nproc)"
if [ -n "${SKIP_REPRODUCE:-}" ] && [ -f scoring/scores_test.json ]; then
  echo "[run] reusing existing reference scores"
else
  bash scripts/reproduce.sh || { echo "[run] reproduce failed"; exit 1; }
fi
echo "[run] reference done $(date)"
python validate.py || true
bash redteam/hardening/run_all.sh
echo "[run] hardening done $(date)"
python validate.py
