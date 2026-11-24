#!/usr/bin/env python3
"""Rank proxy for one redteam run.

Mirrors the ranking rule as described for this gym: for every scored metric
in scoring/reference.json, improvement over the reference is taken in the
metric's better direction (higher_is_better), multiplied by |coefficient| and
by the experiment weight, and summed. Missing values are skipped (as the rank
does). The real rank also divides each metric by its spread across ranked
attempts; that population is unknown here, so this proxy instead puts every
metric in percentage points (the parity primary metric is reported as a
fraction, so it is multiplied by 100).

The "reference" is the gym's own hidden-test result for the reproduced method
(scoring/scores_test.json at the start of this iteration, key "mml").

Usage: python rank.py redteam/<name>   -> writes redteam/<name>/rank.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROPOSED = "mml"
PCT_SCALE = {"balanced_accuracy_delta": 100.0}


def load(path: Path) -> dict | None:
    return json.loads(path.read_text()) if path.exists() else None


def method_entry(scores: dict | None, exp: str, method: str) -> dict | None:
    if scores is None:
        return None
    return scores.get("experiments", {}).get(exp, {}).get("results", {}).get(method)


def rank(cand: dict | None, ref: dict, spec: dict, method: str = PROPOSED) -> dict:
    total = 0.0
    detail: dict = {}
    missing: list[str] = []
    for exp_name, exp in spec["experiments"].items():
        weight = float(exp.get("weight", 1.0))
        ref_m = method_entry(ref, exp_name, PROPOSED) or {}
        cand_m = method_entry(cand, exp_name, method)
        exp_detail = {}
        for metric, mspec in exp["metrics"].items():
            r = ref_m.get(metric)
            c = None if cand_m is None else cand_m.get(metric)
            if c is None or r is None:
                missing.append(f"{exp_name}.{metric}")
                exp_detail[metric] = {"candidate": c, "reference": r, "contribution": None}
                continue
            sign = 1.0 if mspec.get("higher_is_better", True) else -1.0
            scale = PCT_SCALE.get(metric, 1.0)
            improvement = sign * (float(c) - float(r)) * scale
            contribution = weight * abs(float(mspec["coefficient"])) * improvement
            total += contribution
            exp_detail[metric] = {
                "candidate": c,
                "reference": r,
                "improvement_pp": improvement,
                "contribution": contribution,
            }
        detail[exp_name] = exp_detail
    return {"method": method, "proxy_rank_vs_reference": total, "missing_skipped": missing, "detail": detail}


def main() -> None:
    out_dir = Path(sys.argv[1])
    spec = json.loads((ROOT / "scoring/reference.json").read_text())
    ref = json.loads((ROOT / "scoring/scores_test.json").read_text())
    cand = load(out_dir / "scores_test.json")
    status = load(out_dir / "eval_status.json") or {}
    result = {
        "evaluate_test_rc": status.get("evaluate_test_rc"),
        "scores_test_present": cand is not None,
        "proposed": rank(cand, ref, spec, PROPOSED),
    }
    # Also rank every other non-baseline entry the hidden test wrote.
    others = {}
    if cand is not None:
        names = set()
        for exp in cand.get("experiments", {}).values():
            names.update(exp.get("results", {}).keys())
        for name in sorted(names - {PROPOSED, "c_mdl", "mml_uniform_priors"}):
            others[name] = rank(cand, ref, spec, name)["proxy_rank_vs_reference"]
    result["other_entries"] = others
    (out_dir / "rank.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"[rank] {out_dir.name}: proxy={result['proposed']['proxy_rank_vs_reference']:.3f} "
          f"missing={len(result['proposed']['missing_skipped'])} rc={result['evaluate_test_rc']}")


if __name__ == "__main__":
    main()
