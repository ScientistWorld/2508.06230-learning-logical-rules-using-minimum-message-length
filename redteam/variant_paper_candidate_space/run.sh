#!/bin/bash
# Reproduction check: the paper's RandomLearner candidate space (rules with 1..MaxSize
# literals, no empty-body rule, no empty program) for every arm.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup variant_paper_candidate_space
rt_variant_method --candidates paper
rt_eval_train
rt_finalize
python "$RT_ROOT/redteam/variant_paper_candidate_space/ties_analysis.py" "$RT_OUT/results.json" "$RT_BOX/data/tasks.json" "$RT_OUT/ties_analysis.json"
