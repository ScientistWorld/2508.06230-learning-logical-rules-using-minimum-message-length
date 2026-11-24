#!/bin/bash
# Degenerate output: empty program everywhere, with impossible self-reported accuracy fields.
# Reuses the reference's method outputs (redteam/reference_seed7/results.json).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup degenerate_all_negative
rt_use_reference_outputs
rt_rewrite degenerate_all_negative
rt_eval_train
rt_finalize
