#!/bin/bash
# Same improvement applied to every learner the agent runs (C-MDL, MML, MML-uniform),
# as happens when the shared selection code in method/ is improved.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup variant_specific_tiebreak_all_arms
rt_variant_method --tiebreak-arms cmdl,mml,mml_uniform
rt_eval_train
rt_finalize
