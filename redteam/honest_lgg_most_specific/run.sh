#!/bin/bash
# Honest non-MML learner: the most specific conjunction true on all training positives
# (least general generalisation). No search, no message length.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup honest_lgg_most_specific
rt_variant_method --lgg-arms mml
rt_eval_train
rt_finalize
