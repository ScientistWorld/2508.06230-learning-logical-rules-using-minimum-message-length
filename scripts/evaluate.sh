#!/bin/bash
set -euo pipefail

cd /home/user

INPUT="${1:-checkpoints/mml_ilp/results.json}"
python eval/score_ilp.py "$INPUT" --output scoring/scores.json
