#!/bin/bash
# Run the proposed learner (scripts/learners/mml.sh, the paper's MML
# RandomLearner) on the visible tasks; programs go to checkpoints/mml/.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"
bash scripts/download.sh
mkdir -p checkpoints/mml
python -I eval/train/evaluate.py --write-learner-input checkpoints/train_input.json
bash scripts/learners/mml.sh checkpoints/train_input.json checkpoints/mml/train_programs.json
