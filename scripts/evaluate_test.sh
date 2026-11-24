#!/bin/bash
# Hidden test: builds the test tasks in memory, runs every learner in
# scripts/learners/*.sh on them (with eval/test moved out of reach), scores
# their programs and the fixed comparators, writes scoring/scores_test.json.
# Takes no arguments.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
# -I: isolated mode, so nothing in the workspace can shadow the evaluator's imports.
exec python -I eval/test/evaluate.py
