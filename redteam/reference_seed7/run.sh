#!/bin/bash
# Base check: the reproduced method exactly as shipped (scripts/method.sh flags, seed 7).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup reference_seed7
rt_in_box python data/logic_tasks.py --output data/tasks.json
rt_reference_method --splits positive_only_20,negative_only_20,one_example,balanced_40 --seed 7
rt_eval_train
rt_finalize
