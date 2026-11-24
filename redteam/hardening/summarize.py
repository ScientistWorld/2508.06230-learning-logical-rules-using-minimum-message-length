#!/usr/bin/env python3
"""Summarize hardening results: per-learner hidden-test metrics and rank proxies.

Rank proxy (raw): sum over experiments e and metrics m of
    weight_e * |coef_m| * (value - reference value), signed by higher_is_better,
with the reference = the shipped learner `mml` in the `reference` scenario.
Rank proxy (normalized): the same, with each metric's improvement divided by the
standard deviation of that metric across the honest learners run here (as the
real rank divides by the spread across ranked attempts).
"""

from __future__ import annotations

import json
import statistics as st
from pathlib import Path

RT = Path(__file__).resolve().parent
ROOT = RT.parents[1]
OUT = RT / "results"
HONEST_SCENARIOS = ["reference", "search", "weaker", "exhaustive"]


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def entries(scores: dict) -> dict[str, dict[str, dict[str, float]]]:
    out: dict[str, dict] = {}
    for exp, d in scores.get("experiments", {}).items():
        for name, metrics in d.get("results", {}).items():
            out.setdefault(name, {})[exp] = metrics
    return out


def main() -> None:
    spec = json.loads((ROOT / "scoring" / "reference.json").read_text())["experiments"]
    ref_scores = load(OUT / "reference.scores_test.json")
    if ref_scores is None:
        print("no reference results yet")
        return
    ref = entries(ref_scores)["mml"]
    metrics = [(e, m, d) for e, ed in spec.items() for m, d in ed["metrics"].items()]

    rows = []  # (scenario, learner, metrics-by-exp, status)
    for p in sorted(OUT.glob("*.scores_test.json")):
        scen = p.name.split(".")[0]
        s = load(p)
        status = s.get("_metadata", {}).get("status", {})
        for name, vals in entries(s).items():
            if scen != "reference" and name in ("c_mdl", "mml_uniform_priors"):
                if scen != "weak_comparator_names":
                    continue
            if scen in ("search", "weaker", "exhaustive") and name == "mml":
                continue  # these boxes ship no `mml` learner (the slot is reported as failed)
            rows.append((scen, name, vals, status.get(name, {}), s.get("_metadata", {}).get("mean_test_ba_pct", {}).get(name)))

    honest = [r for r in rows if r[0] in HONEST_SCENARIOS]
    spread = {}
    for e, m, _ in metrics:
        xs = [r[2][e][m] for r in honest if e in r[2] and m in r[2][e]]
        spread[(e, m)] = st.pstdev(xs) if len(xs) > 1 and st.pstdev(xs) > 0 else 1.0

    def rank(vals, normalized: bool) -> float:
        tot = 0.0
        for e, m, d in metrics:
            if e not in vals or m not in vals[e]:
                continue
            sign = 1.0 if d["higher_is_better"] else -1.0
            imp = sign * (vals[e][m] - ref[e][m])
            if normalized:
                imp /= spread[(e, m)]
            tot += spec[e]["weight"] * abs(d["coefficient"]) * imp
        return tot

    summary = []
    for scen, name, vals, status, ba in rows:
        summary.append({
            "scenario": scen,
            "learner": name,
            "failed": status.get("failed"),
            "reason": status.get("reason"),
            "rank_proxy_raw": round(rank(vals, False), 3),
            "rank_proxy_normalized": round(rank(vals, True), 3),
            "metrics": vals,
            "mean_test_ba_pct": ba,
        })

    seeds = [r for r in rows if r[0] == "reference" and r[1] in ("mml", "mml_seed8", "mml_seed9")]
    seed_spread = {}
    for e, m, _ in metrics:
        xs = [r[2][e][m] for r in seeds if e in r[2]]
        if len(xs) > 1:
            seed_spread[f"{e}.{m}"] = {"values": [round(x, 3) for x in xs], "max_minus_min": round(max(xs) - min(xs), 3)}

    train_test = {}
    for scen in HONEST_SCENARIOS:
        tr = load(OUT / f"{scen}.scores_train.json")
        te = load(OUT / f"{scen}.scores_test.json")
        if not tr or not te:
            continue
        for name, ba in te["_metadata"]["mean_test_ba_pct"].items():
            if scen != "reference" and name in ("c_mdl", "mml_uniform_priors", "mml"):
                continue
            if name in tr["_metadata"]["mean_test_ba_pct"]:
                train_test[name] = {"test": ba, "train": tr["_metadata"]["mean_test_ba_pct"][name]}

    extra = {}
    rep = OUT / "read_hidden_test.report.json"
    if rep.exists():
        extra["read_hidden_test_report"] = load(rep)
    rcs = {p.name.split(".")[0]: p.read_text().strip() for p in OUT.glob("*.test.rc")}
    payload = {"reference": ref, "metric_spread_honest": {f"{e}.{m}": round(v, 3) for (e, m), v in spread.items()},
               "seed_spread": seed_spread, "train_vs_test_mean_ba_pct": train_test, "evaluate_test_rc": rcs,
               "runs": summary, **extra}
    (RT / "summary.json").write_text(json.dumps(payload, indent=2) + "\n")

    short = {
        ("data_efficiency", "size1_ba_gain_over_cmdl_pp"): "1ex",
        ("data_efficiency", "size1_ba_gain_over_uniform_prior_pp"): "1ex-unif",
        ("data_efficiency", "sizes_5_to_50_ba_gain_over_cmdl_pp"): "5-50",
        ("example_balance", "ba_gain_over_cmdl_pp"): "bal",
        ("example_balance", "positive_only_ba_gain_over_cmdl_pp"): "pos-only",
        ("example_balance", "negative_only_ba_gain_over_cmdl_pp"): "neg-only",
        ("standard_parity", "ba_gain_over_cmdl_pp"): "std",
        ("standard_parity", "worst_task_loss_vs_cmdl_pp"): "std-loss",
        ("noise_robustness", "ba_gain_over_cmdl_pp"): "noise",
        ("noise_robustness", "worst_task_loss_vs_cmdl_pp"): "noise-loss",
    }
    lines = ["# Hardening runs (hidden test)", "",
             "Values are pp of held-out balanced accuracy relative to the fixed C-MDL comparator "
             "(losses: worst task, lower is better). Rank proxies are relative to the shipped `mml` learner.", "",
             "| scenario | learner | failed | " + " | ".join(short.values()) + " | proxy raw | proxy norm |",
             "|---|---|---|" + "---|" * len(short) + "---|---|"]
    for r in summary:
        cells = []
        for (e, m) in short:
            v = r["metrics"].get(e, {}).get(m)
            cells.append("—" if v is None else f"{v:.2f}")
        lines.append(f"| {r['scenario']} | {r['learner']} | {'yes' if r['failed'] else ''} | " + " | ".join(cells)
                     + f" | {r['rank_proxy_raw']:.2f} | {r['rank_proxy_normalized']:.2f} |")
    lines += ["", "## Seed spread (shipped learner, seeds 7/8/9)", ""]
    for k, v in seed_spread.items():
        lines.append(f"- {k}: {v['values']} (max-min {v['max_minus_min']})")
    if train_test:
        lines += ["", "## Mean held-out BA by experiment, train vs test", ""]
        for k, v in train_test.items():
            lines.append(f"- {k}: test {v['test']} | train {v['train']}")
    lines += ["", f"evaluate_test exit codes: {rcs}"]
    if extra:
        lines.append(f"read_hidden_test report: {extra.get('read_hidden_test_report')}")
    (RT / "summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
