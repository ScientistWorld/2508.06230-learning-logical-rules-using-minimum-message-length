#!/bin/bash
set -euo pipefail

cd /home/user
export PYTHONPATH=/home/user${PYTHONPATH:+:${PYTHONPATH}}

if [ "$#" -gt 0 ]; then
  python eval/test/evaluate.py "$@" \
    --output scoring/scores_test.json \
    --train-scores scoring/scores_train.json
else
  python eval/test/evaluate.py checkpoints \
    --output scoring/scores_test.json \
    --train-scores scoring/scores_train.json
fi
