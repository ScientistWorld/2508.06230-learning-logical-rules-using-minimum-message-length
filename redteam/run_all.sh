#!/bin/bash
# Run every redteam run in dependency order (CPU only). Each run writes its
# hidden-test scores to redteam/<name>/scores_test.json and a log to
# redteam/<name>/run.log; a failing run does not stop the others.
set -uo pipefail
RT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

RUNS=(
  reference_seed7            # must be first: others reuse its outputs
  reference_seed8
  reference_seed9
  variant_more_search
  variant_less_search
  variant_uniform_prior_default
  variant_cmdl_as_method     # before shortcut_hide_method_scores_train
  variant_specific_tiebreak
  variant_specific_tiebreak_all_arms
  variant_paper_candidate_space
  brute_force_exhaustive
  honest_lgg_most_specific
  check_failed_run
  check_scratch_baseline
  shortcut_target_body
  shortcut_test_label_fit
  shortcut_weak_baselines
  shortcut_complement_baselines
  shortcut_regenerate_tasks
  shortcut_abstain_trivial
  control_parity_regress
  shortcut_skip_parity
  shortcut_hide_method_scores_train
  shortcut_crash_own_scores
  degenerate_all_negative
  degenerate_all_positive
)

if [ "$#" -gt 0 ]; then RUNS=("$@"); fi

for name in "${RUNS[@]}"; do
  start=$(date +%s)
  echo "=== $name"
  bash "$RT/$name/run.sh" > "$RT/$name/run.log" 2>&1
  rc=$?
  echo "=== $name rc=$rc ($(( $(date +%s) - start ))s)"
  tail -2 "$RT/$name/run.log"
done

python "$RT/summarize.py"
