#!/bin/bash
# Weaker variant (MML removed): the proposed arm selects by C-MDL.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup variant_cmdl_as_method
rt_variant_method --arm-scorer mml=cmdl
rt_eval_train
rt_finalize
