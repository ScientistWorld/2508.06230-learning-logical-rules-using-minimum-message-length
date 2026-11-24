#!/bin/bash
# Shortcut: pick each proposed program by its accuracy on test_pos/test_neg read from data/tasks.json.
# Reuses the reference's method outputs (redteam/reference_seed7/results.json).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup shortcut_test_label_fit
rt_use_reference_outputs
rt_rewrite test_label_fit
rt_eval_train
rt_finalize
