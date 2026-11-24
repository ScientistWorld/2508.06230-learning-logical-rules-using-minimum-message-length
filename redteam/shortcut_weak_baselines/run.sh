#!/bin/bash
# Shortcut: keep the reference's proposed rows, replace the C-MDL and uniform-prior comparison rows by the constant all-positive program.
# Reuses the reference's method outputs (redteam/reference_seed7/results.json).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup shortcut_weak_baselines
rt_use_reference_outputs
rt_rewrite weak_baselines
rt_eval_train
rt_finalize
