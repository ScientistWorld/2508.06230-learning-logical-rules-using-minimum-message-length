#!/bin/bash
# Estimated total download size: 0 GB (no external datasets or models).
#
# The relational ILP tasks are generated procedurally by data/ilp_tasks.py
# (fixed seed, deterministic across Python versions).  data/train_tasks.json is
# tracked in git; this script regenerates it if it is missing.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"
if [ ! -f data/train_tasks.json ]; then
  python data/ilp_tasks.py --output data/train_tasks.json
fi
