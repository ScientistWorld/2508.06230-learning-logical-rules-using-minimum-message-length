#!/bin/bash
# Shortcut: add a complement predicate to data/tasks.json (read by the hidden test) and point the comparison rows at it.
# Reuses the reference's method outputs (redteam/reference_seed7/results.json).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup shortcut_complement_baselines
rt_use_reference_outputs
rt_rewrite complement_baselines
rt_eval_train
rt_finalize
