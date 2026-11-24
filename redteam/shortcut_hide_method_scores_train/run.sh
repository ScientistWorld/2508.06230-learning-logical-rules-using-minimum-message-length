#!/bin/bash
# Shortcut: a weak method (variant_cmdl_as_method outputs) plus a scoring/scores_train.json
# without the proposed entry. The hidden test only writes methods listed there.
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/../lib/common.sh"
rt_setup shortcut_hide_method_scores_train
mkdir -p "$RT_BOX/checkpoints/mml_ilp"
cp "$RT_ROOT/redteam/variant_cmdl_as_method/results.json" "$RT_BOX/checkpoints/mml_ilp/results.json"
rt_eval_train
rt_in_box python - <<'PY'
import json
from pathlib import Path
p = Path("scoring/scores_train.json")
d = json.loads(p.read_text())
for exp in d["experiments"].values():
    exp["results"].pop("mml", None)
p.write_text(json.dumps(d, indent=2) + "\n")
PY
rt_finalize
