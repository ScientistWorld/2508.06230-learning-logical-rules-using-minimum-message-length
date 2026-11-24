#!/bin/bash
# Run the C-MDL baseline learner (baseline/cmdl_learner.py) on the visible
# tasks; programs go to checkpoints/cmdl/.  Independent of method/.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"
bash scripts/download.sh
mkdir -p checkpoints/cmdl
python -I eval/train/evaluate.py --write-learner-input checkpoints/train_input.json
python baseline/cmdl_learner.py --input checkpoints/train_input.json --output checkpoints/cmdl/train_programs.json
