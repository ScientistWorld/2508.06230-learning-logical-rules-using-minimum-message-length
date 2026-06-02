#!/usr/bin/env python3
"""Evaluate learner outputs without importing the method implementation."""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

from eval.program_eval import attach_recomputed_metrics


def rows_by_split_and_scorer(rows: list[dict]) -> dict[tuple[str, str], list[dict]]:
    out: dict[tuple[str, str], list[dict]] = {}
    for row in rows:
        key = (row["split"], row["scorer"] + ("_uniform" if row.get("uniform_prior") else ""))
        out.setdefault(key, []).append(row)
    return out


def paired_metrics(rows: list[dict], split: str, proposed: str = "mml", baseline: str = "cmdl") -> dict[str, float]:
    by_task = {(r["task"], r["scorer"] + ("_uniform" if r.get("uniform_prior") else "")): r for r in rows if r["split"] == split}
    balanced_deltas = []
    tpr_deltas = []
    tnr_deltas = []
    losses = []
    for task, method in list(by_task):
        if method != proposed:
            continue
        proposed_row = by_task[(task, proposed)]
        baseline_row = by_task[(task, baseline)]
        balanced_delta = 100.0 * (
            proposed_row["test_balanced_accuracy"] - baseline_row["test_balanced_accuracy"]
        )
        balanced_deltas.append(balanced_delta)
        tpr_deltas.append(100.0 * (proposed_row["test_tpr"] - baseline_row["test_tpr"]))
        tnr_deltas.append(100.0 * (proposed_row["test_tnr"] - baseline_row["test_tnr"]))
        losses.append(max(0.0, -balanced_delta))
    if not balanced_deltas:
        raise ValueError(f"no paired rows for {split}: {proposed} vs {baseline}")
    return {
        "balanced_accuracy_delta_pct": statistics.mean(balanced_deltas),
        "tpr_delta_pct": statistics.mean(tpr_deltas),
        "tnr_delta_pct": statistics.mean(tnr_deltas),
        "max_pairwise_loss_pct": max(losses),
    }


def mean_metric(rows: list[dict], split: str, scorer: str, metric: str) -> float:
    values = [
        r[metric]
        for r in rows
        if r["split"] == split and (r["scorer"] + ("_uniform" if r.get("uniform_prior") else "")) == scorer
    ]
    if not values:
        raise ValueError(f"no rows for {split}/{scorer}/{metric}")
    return statistics.mean(values)


def score(input_path: Path, tasks_path: Path) -> dict:
    artifact = json.loads(input_path.read_text())
    rows = attach_recomputed_metrics(artifact["results"], json.loads(tasks_path.read_text()))
    pos_metrics = paired_metrics(rows, "positive_only_20")
    neg_metrics = paired_metrics(rows, "negative_only_20")
    one_metrics = paired_metrics(rows, "one_example")
    prior_metrics = paired_metrics(rows, "one_example", proposed="mml", baseline="mml_uniform")

    return {
        "experiments": {
            "positive_only_balance": {
                "results": {
                    "c_mdl": {
                        "balanced_accuracy_delta_pct": 0.0,
                        "tpr_delta_pct": 0.0,
                        "tnr_delta_pct": 0.0,
                        "max_pairwise_loss_pct": 0.0,
                    },
                    "mml": pos_metrics,
                }
            },
            "negative_only_balance": {
                "results": {
                    "c_mdl": {
                        "balanced_accuracy_delta_pct": 0.0,
                        "tpr_delta_pct": 0.0,
                        "tnr_delta_pct": 0.0,
                        "max_pairwise_loss_pct": 0.0,
                    },
                    "mml": neg_metrics,
                }
            },
            "balanced_general_parity": {
                "results": {
                    "c_mdl": {
                        "balanced_accuracy_delta_pct": 0.0,
                        "tpr_delta_pct": 0.0,
                        "tnr_delta_pct": 0.0,
                        "max_pairwise_loss_pct": 0.0,
                    },
                    "mml": paired_metrics(rows, "balanced_40"),
                }
            },
            "one_example_data_efficiency": {
                "results": {
                    "c_mdl": {
                        "balanced_accuracy_delta_pct": 0.0,
                        "tpr_delta_pct": 0.0,
                        "tnr_delta_pct": 0.0,
                        "max_pairwise_loss_pct": 0.0,
                    },
                    "mml": one_metrics,
                }
            },
            "generality_prior_ablation": {
                "results": {
                    "mml_uniform_priors": {
                        "balanced_accuracy_delta_pct": 0.0,
                        "tpr_delta_pct": 0.0,
                        "tnr_delta_pct": 0.0,
                        "max_pairwise_loss_pct": 0.0,
                    },
                    "mml": prior_metrics,
                }
            },
        }
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default="checkpoints/mml_ilp/results.json")
    parser.add_argument("--output", default="scoring/scores.json")
    parser.add_argument("--tasks", default="data/tasks.json")
    args = parser.parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(score(Path(args.input), Path(args.tasks)), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
