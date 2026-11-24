#!/bin/bash
# End-to-end reference reproduction: tasks, fixed comparators, then the
# train and hidden-test evaluations of every learner on disk (the reference
# ships one: scripts/learners/mml.sh).
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
bash scripts/download.sh
bash scripts/build_fixed_baselines.sh
bash scripts/evaluate_train.sh
bash scripts/evaluate_test.sh
cp scoring/scores_test.json scoring/scores.json
