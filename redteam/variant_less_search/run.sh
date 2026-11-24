#!/bin/bash
# Weaker variant (less search): no random programs, rules of at most one literal.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup variant_less_search
rt_in_box python method/run_mml_ilp.py --tasks data/tasks.json --output checkpoints/mml_ilp/results.json \
  --splits one_example,balanced_40 --random-programs 0 --max-rule-size 1 --max-clauses 5
rt_eval_train
rt_finalize
