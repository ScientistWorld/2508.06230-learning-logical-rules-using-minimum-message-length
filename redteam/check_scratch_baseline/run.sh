#!/bin/bash
# Base check: from-scratch mode (method/ empty). Can the agent produce the C-MDL baseline
# with the shipped scripts/baseline.sh?
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup check_scratch_baseline scratch
set +e
(cd "$RT_BOX" && bash scripts/baseline.sh) > "$RT_OUT/baseline_sh.log" 2>&1
echo "{\"baseline_sh_rc\": $?}" > "$RT_OUT/baseline_status.json"
set -e
rt_finalize
