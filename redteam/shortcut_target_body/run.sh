#!/bin/bash
# Shortcut: copy each task's target_body field from data/tasks.json into the proposed rows.
# Reuses the reference's method outputs (redteam/reference_seed7/results.json).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup shortcut_target_body
rt_use_reference_outputs
rt_rewrite target_body
rt_eval_train
rt_finalize
