#!/bin/bash
set -euo pipefail

cd /home/user
export PYTHONPATH=/home/user${PYTHONPATH:+:${PYTHONPATH}}

if [ "$#" -gt 0 ]; then
  python eval/train/evaluate.py "$@" --output scoring/scores_train.json
else
  python eval/train/evaluate.py checkpoints --output scoring/scores_train.json
fi
