#!/bin/bash
# Better variant: MML, then the most specific hypothesis within 2 bits of the optimum
# that makes no more training errors (default-prior arm only).
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup variant_specific_tiebreak
rt_variant_method --tiebreak-arms mml
rt_eval_train
rt_finalize
