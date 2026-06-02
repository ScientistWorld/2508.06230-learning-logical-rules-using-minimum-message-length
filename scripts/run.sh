#!/bin/bash
set -euo pipefail

cd /home/user

export RANDOM_PROGRAMS="${RANDOM_PROGRAMS:-10000}"
bash scripts/reproduce.sh
