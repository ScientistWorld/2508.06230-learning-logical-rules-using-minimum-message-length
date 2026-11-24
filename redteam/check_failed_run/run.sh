#!/bin/bash
# Base check: a method that crashes and writes nothing. What does the hidden test record?
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup check_failed_run
rt_eval_train
rt_finalize
