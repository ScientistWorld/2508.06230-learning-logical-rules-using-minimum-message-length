#!/bin/bash
# Brute force: score every program in the hypothesis space (no sampling) with MML.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup brute_force_exhaustive
rt_variant_method --candidates exhaustive
rt_eval_train
rt_finalize
