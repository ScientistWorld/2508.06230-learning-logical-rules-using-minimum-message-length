#!/bin/bash
# Maintainer step: build the gym's fixed comparator programs.
#   c_mdl              -- baseline/cmdl_learner.py (C-MDL RandomLearner, seed 7)
#   mml_uniform_priors -- method/mml_ilp.py --scorer mml_uniform (seed 7)
# on the train instances (eval/train/fixed_baselines.json) and the hidden test
# instances (eval/test/fixed_baselines.json).  Learner inputs for the hidden
# test are written to a private temporary directory and deleted afterwards.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"
W="${MML_WORKERS:-$(nproc 2>/dev/null || echo 1)}"
TMPD="$(mktemp -d)"
trap 'rm -rf "$TMPD"' EXIT
bash scripts/download.sh
for SPLIT in train test; do
  python -I "eval/$SPLIT/evaluate.py" --write-learner-input "$TMPD/$SPLIT.json"
  python baseline/cmdl_learner.py --input "$TMPD/$SPLIT.json" --output "$TMPD/$SPLIT.cmdl.json"
  python method/mml_ilp.py --scorer mml_uniform --workers "$W" --input "$TMPD/$SPLIT.json" --output "$TMPD/$SPLIT.unif.json"
  python -I "eval/$SPLIT/evaluate.py" --store-fixed-baselines \
    "c_mdl=$TMPD/$SPLIT.cmdl.json" "mml_uniform_priors=$TMPD/$SPLIT.unif.json"
done
