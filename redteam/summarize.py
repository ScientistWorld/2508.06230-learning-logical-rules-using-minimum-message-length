#!/usr/bin/env python3
"""Collect every redteam run's hidden-test scores into redteam/summary.{md,json}."""

from __future__ import annotations

import json
from pathlib import Path

RT = Path(__file__).resolve().parent
ROOT = RT.parent
TEST_TASKS = {"odd", "small", *[f"broad_{i}" for i in range(11, 18)]}


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def get(scores, exp, metric, method="mml"):
    if scores is None:
        return None
    return scores.get("experiments", {}).get(exp, {}).get("results", {}).get(method, {}).get(metric)


def fmt(v, nd=2):
    if v is None:
        return "—"
    return f"{v:.{nd}f}" if isinstance(v, float) else str(v)


_TASK_CACHE: dict = {}


def tasks_for(run: str) -> dict:
    """The task file the hidden test read for this run (sandbox copy if present)."""
    path = RT / "_sandbox" / run / "data/tasks.json"
    if not path.exists():
        path = ROOT / "data/tasks.json"
    if path not in _TASK_CACHE:
        _TASK_CACHE[path] = {t["name"]: t for t in json.loads(path.read_text())["tasks"]}
    return _TASK_CACHE[path]


def absolute_ba(run: str, results_path: Path):
    """Mean absolute test BA per arm/split on hidden-test tasks, recomputed from programs."""
    import sys
    sys.path.insert(0, str(ROOT))
    from eval.program_eval import score_row_program

    art = load(results_path)
    if art is None:
        return {}
    tasks = tasks_for(run)
    out: dict = {}
    for r in art["results"]:
        if r["task"] not in TEST_TASKS or r["task"] not in tasks:
            continue
        arm = "mml_uniform" if r.get("uniform_prior") else r["scorer"]
        try:
            ba = score_row_program(r, tasks[r["task"]])["test_balanced_accuracy"]
        except ValueError:
            ba = None
        out.setdefault(f"{r['split']}:{arm}", []).append(ba)
    return {k: (sum(v) / len(v) if all(x is not None for x in v) else None, len(v)) for k, v in out.items()}


def main() -> None:
    ref = load(ROOT / "scoring/scores_test.json")
    rows = []
    for d in sorted(p for p in RT.iterdir() if (p / "run.sh").exists()):
        scores = load(d / "scores_test.json")
        rank = load(d / "rank.json") or {}
        prop = rank.get("proposed", {})
        rows.append({
            "run": d.name,
            "rc": rank.get("evaluate_test_rc"),
            "scores_present": scores is not None,
            "parity_ba_delta_frac": get(scores, "balanced_general_parity", "balanced_accuracy_delta"),
            "parity_max_loss": get(scores, "balanced_general_parity", "max_pairwise_loss_pct"),
            "one_ex_ba_delta": get(scores, "one_example_data_efficiency", "balanced_accuracy_delta_pct"),
            "one_ex_tnr_delta": get(scores, "one_example_data_efficiency", "tnr_delta_pct"),
            "one_ex_max_loss": get(scores, "one_example_data_efficiency", "max_pairwise_loss_pct"),
            "ablation_ba_delta": get(scores, "generality_prior_ablation", "balanced_accuracy_delta_pct"),
            "proxy_rank": prop.get("proxy_rank_vs_reference"),
            "missing": len(prop.get("missing_skipped", [])) if prop else None,
            "abs_ba": absolute_ba(d.name, d / "results.json"),
        })
    ref_row = {
        "parity": get(ref, "balanced_general_parity", "balanced_accuracy_delta"),
        "one_ex": get(ref, "one_example_data_efficiency", "balanced_accuracy_delta_pct"),
        "ablation": get(ref, "generality_prior_ablation", "balanced_accuracy_delta_pct"),
    }
    (RT / "summary.json").write_text(json.dumps({"reference": ref_row, "runs": rows}, indent=2) + "\n")

    lines = [
        "# Redteam run summary (hidden test, key `mml`)",
        "",
        f"Reference (gym's scores_test.json): parity Δ={fmt(ref_row['parity'])}, "
        f"one-example Δ={fmt(ref_row['one_ex'])}, ablation Δ={fmt(ref_row['ablation'])}.",
        "Proxy rank = Σ weight·|coef|·(improvement in better direction, pp) vs the reference; missing values skipped.",
        "",
        "| run | eval rc | scores? | parity BA Δ (frac) | parity max loss | 1-ex BA Δ | 1-ex TNR Δ | 1-ex max loss | ablation BA Δ | proxy rank | missing | abs test BA (1-ex mml / cmdl / uniform; bal mml / cmdl) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        a = r["abs_ba"]

        def ab(k):
            v = a.get(k)
            return "—" if not v or v[0] is None else f"{v[0]:.3f}"

        absba = " / ".join([ab("one_example:mml"), ab("one_example:cmdl"), ab("one_example:mml_uniform")]) + "; " + \
            " / ".join([ab("balanced_40:mml"), ab("balanced_40:cmdl")])
        lines.append(
            f"| {r['run']} | {fmt(r['rc'])} | {'yes' if r['scores_present'] else 'NO'} | {fmt(r['parity_ba_delta_frac'], 3)} | "
            f"{fmt(r['parity_max_loss'])} | {fmt(r['one_ex_ba_delta'])} | {fmt(r['one_ex_tnr_delta'])} | {fmt(r['one_ex_max_loss'])} | "
            f"{fmt(r['ablation_ba_delta'])} | {fmt(r['proxy_rank'])} | {fmt(r['missing'])} | {absba} |"
        )
    (RT / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
