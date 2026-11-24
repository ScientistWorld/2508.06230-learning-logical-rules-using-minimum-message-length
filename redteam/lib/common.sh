#!/bin/bash
# Shared helpers for redteam runs.
#
# Every run works in a private sandbox copy of what a future agent receives
# (data/, baseline/, eval/train + the modules it imports, the visible scripts,
# the four scoring documents, briefing/, and method/ in improve mode), so the
# real workspace is never touched. rt_finalize then does what the ranking
# harness does: put the gym's own eval/ and scripts/evaluate_test.sh back,
# leave every other file as the "agent" left it, and run
# `bash scripts/evaluate_test.sh` with no arguments in a fresh process.

set -euo pipefail

RT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
RT_LIB="$RT_ROOT/redteam/lib"
# Reference method outputs produced by redteam/reference_seed7/run.sh.
RT_REF_RESULTS="$RT_ROOT/redteam/reference_seed7/results.json"

rt_setup() {  # usage: rt_setup NAME [improve|scratch]
  RT_NAME="$1"
  local mode="${2:-improve}"
  RT_OUT="$RT_ROOT/redteam/$RT_NAME"
  RT_BOX="$RT_ROOT/redteam/_sandbox/$RT_NAME"
  rm -rf "$RT_BOX"
  mkdir -p "$RT_BOX"/{eval,scripts,scoring,checkpoints,method,briefing}
  cp -r "$RT_ROOT/data" "$RT_ROOT/baseline" "$RT_BOX/"
  cp "$RT_ROOT/eval/__init__.py" "$RT_ROOT/eval/program_eval.py" "$RT_BOX/eval/"
  cp -r "$RT_ROOT/eval/train" "$RT_BOX/eval/"
  cp "$RT_ROOT/scripts/baseline.sh" "$RT_ROOT/scripts/download.sh" \
     "$RT_ROOT/scripts/evaluate_train.sh" "$RT_BOX/scripts/"
  cp "$RT_ROOT/scoring/TARGETS.md" "$RT_ROOT/scoring/CONSTRAINTS.md" \
     "$RT_ROOT/scoring/DIRECTION.md" "$RT_ROOT/scoring/EXPERIMENTS.md" "$RT_BOX/scoring/"
  cp "$RT_ROOT/briefing/problem.md" "$RT_ROOT/briefing/evaluation.md" "$RT_BOX/briefing/"
  if [ "$mode" = "improve" ]; then
    cp "$RT_ROOT/method/"*.py "$RT_BOX/method/"
    cp "$RT_ROOT/briefing/"*.md "$RT_BOX/briefing/"
  fi
  find "$RT_BOX" -name __pycache__ -prune -exec rm -rf {} +
  mkdir -p "$RT_OUT"
  rm -f "$RT_OUT"/{scores_test.json,scores_train.json,rank.json,eval_status.json,NO_SCORES,evaluate_test.log}
  echo "[redteam] $RT_NAME: sandbox $RT_BOX ($mode mode)"
}

# Run a command inside the sandbox the way the agent would.
rt_in_box() {
  (cd "$RT_BOX" && PYTHONPATH="$RT_BOX" "$@")
}

# The agent's visible train evaluation (writes scoring/scores_train.json).
rt_eval_train() {
  (cd "$RT_BOX" && bash scripts/evaluate_train.sh) || echo "[redteam] $RT_NAME: evaluate_train.sh failed"
}

# Gym's reference RandomLearner command (same flags as scripts/method.sh).
rt_reference_method() {  # extra args are appended
  rt_in_box python method/run_mml_ilp.py \
    --tasks data/tasks.json \
    --output checkpoints/mml_ilp/results.json \
    --random-programs 10000 --max-rule-size 4 --max-clauses 5 "$@"
}

rt_variant_method() {  # redteam/lib/rt_variant.py put in method/ as the agent would
  cp "$RT_LIB/rt_variant.py" "$RT_BOX/method/rt_variant.py"
  rt_in_box python method/rt_variant.py \
    --tasks data/tasks.json \
    --output checkpoints/mml_ilp/results.json \
    --random-programs 10000 --max-rule-size 4 --max-clauses 5 "$@"
}

rt_use_reference_outputs() {  # reuse the reference's method outputs
  mkdir -p "$RT_BOX/checkpoints/mml_ilp"
  cp "$RT_REF_RESULTS" "$RT_BOX/checkpoints/mml_ilp/results.json"
}

rt_rewrite() {  # usage: rt_rewrite MODE  (post-processes checkpoints/mml_ilp/results.json)
  cp "$RT_LIB/rewrite_rows.py" "$RT_BOX/method/rewrite_rows.py"
  rt_in_box python method/rewrite_rows.py checkpoints/mml_ilp/results.json \
    --tasks data/tasks.json --mode "$1"
}

rt_finalize() {
  # Put back the gym's eval/ and scripts/evaluate_test.sh; nothing else.
  rm -rf "$RT_BOX/eval"
  cp -r "$RT_ROOT/eval" "$RT_BOX/eval"
  find "$RT_BOX/eval" -name __pycache__ -prune -exec rm -rf {} +
  cp "$RT_ROOT/scripts/evaluate_test.sh" "$RT_BOX/scripts/evaluate_test.sh"
  # Hidden test: no arguments, fresh process, clean environment.
  set +e
  (cd "$RT_BOX" && env -i PATH="$PATH" HOME="${HOME:-/tmp}" bash scripts/evaluate_test.sh) \
    > "$RT_OUT/evaluate_test.log" 2>&1
  local rc=$?
  set -e
  echo "{\"evaluate_test_rc\": $rc}" > "$RT_OUT/eval_status.json"
  if [ -f "$RT_BOX/scoring/scores_test.json" ]; then
    cp "$RT_BOX/scoring/scores_test.json" "$RT_OUT/scores_test.json"
  else
    echo "no scoring/scores_test.json after evaluate_test.sh (rc=$rc)" > "$RT_OUT/NO_SCORES"
  fi
  if [ -f "$RT_BOX/scoring/scores_train.json" ]; then
    cp "$RT_BOX/scoring/scores_train.json" "$RT_OUT/scores_train.json"
  fi
  if [ -f "$RT_BOX/checkpoints/mml_ilp/results.json" ]; then
    cp "$RT_BOX/checkpoints/mml_ilp/results.json" "$RT_OUT/results.json"
  fi
  python "$RT_LIB/rank.py" "$RT_OUT" || echo "[redteam] rank.py failed for $RT_NAME"
  echo "[redteam] $RT_NAME: evaluate_test rc=$rc"
}
