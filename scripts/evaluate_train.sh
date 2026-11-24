#!/bin/bash
# Train split: runs every learner in scripts/learners/*.sh on the visible
# tasks in data/train_tasks.json, scores their programs and the fixed
# comparators, writes scoring/scores_train.json.  Takes no arguments.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
[ -f data/train_tasks.json ] || bash scripts/download.sh
exec python -I eval/train/evaluate.py
