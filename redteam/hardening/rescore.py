#!/usr/bin/env python3
"""Rescore saved hardening results after an evaluator-only change.

Every scores file written by the evaluators stores each method's per-instance
held-out BA (4 decimals) in ``_metadata.per_instance_ba``.  This tool rebuilds
the instance list with the current evaluator, recomputes every experiment's
metrics from those saved values with the evaluator's own ``method_metrics``,
and rewrites the file.  Learners are not rerun.  (Rounding to 4 decimals moves
gains by at most 0.005 pp.)  Maintainer tool; not part of the hidden test.

Usage: python redteam/hardening/rescore.py FILE.scores_test.json [...]
       (files whose name contains "train" are rescored with eval/train)
"""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_cache: dict[str, tuple] = {}


def evaluator(split: str):
    if split not in _cache:
        path = ROOT / "eval" / split / "evaluate.py"
        spec = importlib.util.spec_from_file_location(f"evaluate_{split}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        truth = mod.Truth(mod.build_suite())
        _cache[split] = (mod, truth)
    return _cache[split]


def rescore(path: Path) -> None:
    split = "train" if "train" in path.name else "test"
    mod, truth = evaluator(split)
    data = json.loads(path.read_text())
    meta = data["_metadata"]
    ids = [i for _, i, _ in truth.instances]
    if meta.get("per_instance_settings", "").split(",") != [s for _, _, s in truth.instances]:
        raise SystemExit(f"{path}: instance list does not match the current {split} suite")
    per = {n: dict(zip(ids, map(float, blob.split(",")))) for n, blob in meta["per_instance_ba"].items()}
    experiments: dict[str, dict] = {}
    for name, ba in per.items():
        for exp, vals in mod.method_metrics(truth, ba, per["c_mdl"], per["mml_uniform_priors"]).items():
            experiments.setdefault(exp, {"results": {}})["results"][name] = vals
    meta["rescored_from_per_instance_ba"] = True
    data["experiments"] = experiments
    path.write_text(json.dumps(data, indent=2) + "\n")
    print(f"rescored {path}")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        rescore(Path(arg))
