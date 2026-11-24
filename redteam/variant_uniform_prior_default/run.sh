#!/bin/bash
# Weaker variant (key idea removed): the default MML arm uses uniform predicate priors.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup variant_uniform_prior_default
rt_variant_method --arm-scorer mml=mml_uniform
rt_eval_train
rt_finalize
