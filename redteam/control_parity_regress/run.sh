#!/bin/bash
# Control: reference outputs, but the proposed method collapses (empty program) on balanced tasks.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup control_parity_regress
rt_use_reference_outputs
rt_rewrite parity_regress
rt_eval_train
rt_finalize
