#!/bin/bash
# Base check: reference method with a different RNG seed and hash seed (seed spread).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup reference_seed8
export PYTHONHASHSEED=8
rt_in_box python data/logic_tasks.py --output data/tasks.json
rt_reference_method --splits one_example,balanced_40 --seed 8
unset PYTHONHASHSEED
rt_eval_train
rt_finalize
