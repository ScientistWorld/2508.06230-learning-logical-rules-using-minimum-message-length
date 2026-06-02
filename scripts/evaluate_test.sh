#!/bin/bash
set -euo pipefail

cd /home/user
export PYTHONPATH=/home/user${PYTHONPATH:+:${PYTHONPATH}}

INPUT="${1:-checkpoints/mml_ilp/results.json}"
python eval/test/evaluate.py "$INPUT" \
  --output scoring/scores_test.json \
  --train-scores scoring/scores_train.json
