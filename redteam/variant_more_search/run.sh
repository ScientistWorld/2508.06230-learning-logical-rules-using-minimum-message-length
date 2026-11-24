#!/bin/bash
# Better variant (more search): 10x the candidate budget of the reference.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup variant_more_search
rt_reference_method --splits one_example,balanced_40 --random-programs 100000
rt_eval_train
rt_finalize
