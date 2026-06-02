#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"

python data/logic_tasks.py --output data/tasks.json
python method/run_mml_ilp.py \
  --tasks data/tasks.json \
  --output checkpoints/mml_ilp/results.json \
  --splits positive_only_20,negative_only_20,one_example,balanced_40 \
  --random-programs "${RANDOM_PROGRAMS:-10000}" \
  --max-rule-size 4 \
  --max-clauses 5

bash scripts/evaluate.sh checkpoints/mml_ilp/results.json
