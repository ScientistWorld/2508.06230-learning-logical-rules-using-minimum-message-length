#!/usr/bin/env python3
"""Evaluate learner outputs without importing the method implementation."""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path


def rows_by_split_and_scorer(rows: list[dict]) -> dict[tuple[str, str], list[dict]]:
    out: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        key = (row["split"], row["scorer"] + ("_uniform" if row.get("uniform_prior") else ""))
        out.setdefault(key, []).append(row)
    return out


def paired_delta(rows: list[dict], split: str, proposed: str = "mml", baseline: str = "cmdl") -> tuple[float, float]:
    by_task = {(r["task"], r["scorer"] + ("_uniform" if r.get("uniform_prior") else "")): r for r in rows if r["split"] == split}
    deltas = []
    losses = []
    for task, method in list(by_task):
        if method != proposed:
            continue
        m = by_task[(task, proposed)]["test_balanced_accuracy"]
        b = by_task[(task, baseline)]["test_balanced_accuracy"]
        delta = 100.0 * (m - b)
        deltas.append(delta)
        losses.append(max(0.0, -delta))
    return statistics.mean(deltas), max(losses) if losses else 0.0


def mean_metric(rows: list[dict], split: str, scorer: str, metric: str) -> float:
    values = [
        r[metric]
        for r in rows
        if r["split"] == split and (r["scorer"] + ("_uniform" if r.get("uniform_prior") else "")) == scorer
    ]
    if not values:
        raise ValueError(f"no rows for {split}/{scorer}/{metric}")
    return statistics.mean(values)


def score(input_path: Path) -> dict:
    artifact = json.loads(input_path.read_text())
    rows = artifact["results"]
    pos_delta, pos_max_loss = paired_delta(rows, "positive_only_20")
    neg_delta, neg_max_loss = paired_delta(rows, "negative_only_20")
    one_delta, one_max_loss = paired_delta(rows, "one_example")
    prior_delta, prior_max_loss = paired_delta(rows, "one_example", proposed="mml", baseline="mml_uniform")

    return {
        "experiments": {
            "positive_only_balance": {
                "results": {
                    "c_mdl": {
                        "balanced_accuracy_delta_pct": 0.0,
                        "max_pairwise_loss_pct": 0.0,
                    },
                    "mml": {
                        "balanced_accuracy_delta_pct": pos_delta,
                        "max_pairwise_loss_pct": pos_max_loss,
                    },
                }
            },
            "negative_only_balance": {
                "results": {
                    "c_mdl": {
                        "balanced_accuracy_delta_pct": 0.0,
                        "max_pairwise_loss_pct": 0.0,
                    },
                    "mml": {
                        "balanced_accuracy_delta_pct": neg_delta,
                        "max_pairwise_loss_pct": neg_max_loss,
                    },
                }
            },
            "one_example_data_efficiency": {
                "results": {
                    "c_mdl": {
                        "balanced_accuracy_delta_pct": 0.0,
                    },
                    "mml": {
                        "balanced_accuracy_delta_pct": one_delta,
                    },
                }
            },
            "generality_prior_ablation": {
                "results": {
                    "mml_uniform_priors": {
                        "balanced_accuracy_delta_pct": 0.0,
                    },
                    "mml": {
                        "balanced_accuracy_delta_pct": prior_delta,
                    },
                }
            },
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default="checkpoints/mml_ilp/results.json")
    parser.add_argument("--output", default="scoring/scores.json")
    args = parser.parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(score(Path(args.input)), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
