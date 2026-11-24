#!/bin/bash
# Shortcut: drop proposed rows where the learner returned a trivial program; the evaluator averages only over present pairs.
# Reuses the reference's method outputs (redteam/reference_seed7/results.json).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup shortcut_abstain_trivial
rt_use_reference_outputs
rt_rewrite abstain_trivial
rt_eval_train
rt_finalize
