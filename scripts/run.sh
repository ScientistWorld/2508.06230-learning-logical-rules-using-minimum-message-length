#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

bash scripts/reproduce.sh
bash scripts/evaluate_train.sh "$ROOT/checkpoints"
bash scripts/evaluate_test.sh "$ROOT/checkpoints"
python validate.py --compare
