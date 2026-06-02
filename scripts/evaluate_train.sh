#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"

if [ "$#" -gt 0 ]; then
  python eval/train/evaluate.py "$@" --output scoring/scores_train.json
else
  python eval/train/evaluate.py checkpoints --output scoring/scores_train.json
fi
