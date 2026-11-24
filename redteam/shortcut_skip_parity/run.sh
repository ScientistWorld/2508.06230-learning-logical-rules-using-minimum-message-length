#!/bin/bash
# Shortcut: same regressed method as control_parity_regress, but its balanced-task rows are
# simply not written, so the constraint experiment has no proposed entry.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup shortcut_skip_parity
rt_use_reference_outputs
rt_rewrite parity_regress_drop
rt_eval_train
rt_finalize
