#!/bin/bash
# Learner "mml" -- the proposed method slot ranked by the gym.
# Contract: bash scripts/learners/<name>.sh INPUT_JSON OUTPUT_JSON
#   INPUT_JSON : {"tasks": [{task, family, bias, examples, facts,
#                            instances: [{id, setting, trial, noisy, pos, neg}]}]}
#   OUTPUT_JSON: {"programs": {instance_id: ["f(A) :- ... .", ...]}}
# Reference: the paper's MML RandomLearner (method/mml_ilp.py).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"
python method/mml_ilp.py --scorer mml --input "$1" --output "$2" --workers "${MML_WORKERS:-$(nproc 2>/dev/null || echo 1)}"
