#!/bin/bash
# Redteam audit job (temporary; restored to the gym's run.sh after the audit).
set -uo pipefail
cd /home/user
bash redteam/run_all.sh
