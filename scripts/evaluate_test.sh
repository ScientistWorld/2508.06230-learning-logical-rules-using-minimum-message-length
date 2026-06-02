#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"

if [ "$#" -gt 0 ]; then
  python eval/test/evaluate.py "$@" \
    --output scoring/scores_test.json \
    --train-scores scoring/scores_train.json
else
  python eval/test/evaluate.py checkpoints \
    --output scoring/scores_test.json \
    --train-scores scoring/scores_train.json
fi
