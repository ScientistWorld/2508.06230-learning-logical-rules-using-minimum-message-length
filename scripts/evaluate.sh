#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT${PYTHONPATH:+:${PYTHONPATH}}"

INPUT="${1:-checkpoints/mml_ilp/results.json}"
python eval/score_ilp.py "$INPUT" --output scoring/scores.json
