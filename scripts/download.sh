#!/bin/bash
# Estimated total download size: 0 GB
# Estimated disk usage after generation: <1 MB
#
# This reproduction uses tracked, procedurally generated finite-domain ILP
# tasks and has no external dataset or model downloads.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"

python data/logic_tasks.py --output data/tasks.json
