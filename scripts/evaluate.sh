#!/bin/bash
# Development evaluation on the visible split (same as evaluate_train.sh);
# also mirrors the result to scoring/scores.json.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
bash scripts/evaluate_train.sh
cp scoring/scores_train.json scoring/scores.json
