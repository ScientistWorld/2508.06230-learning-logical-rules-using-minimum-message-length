#!/usr/bin/env python3
"""Score the held-out test evaluation slice from method output artifacts.

This evaluator is method-agnostic and independent of eval/train/. When a train
score file is present, the test slice emits exactly the same method keys per
experiment so train/test gaps are directly comparable.
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path


SLICE = "test"
TASKS = {
    "odd",
    "small",
    "large_and_mod5_3",
    "broad_1",
    "broad_3",
    "broad_5",
    "broad_7",
    "broad_9",
    "broad_11",
    "broad_13",
    "broad_15",
    "broad_17",
}


def scorer_key(row: dict) -> str:
    key = row["scorer"]
    if row.get("uniform_prior"):
        key += "_uniform"
    return key


def method_name(raw_key: str) -> str:
    aliases = {
        "cmdl": "c_mdl",
        "mml_uniform": "mml_uniform_priors",
    }
    return aliases.get(raw_key, raw_key)


def raw_key(method: str) -> str:
    aliases = {
        "c_mdl": "cmdl",
        "mml_uniform_priors": "mml_uniform",
    }
    return aliases.get(method, method)


def rows_for_slice(rows: list[dict]) -> list[dict]:
    return [row for row in rows if row["task"] in TASKS]


def available_methods(rows: list[dict], split: str) -> list[str]:
    keys = sorted({scorer_key(row) for row in rows if row["split"] == split})
    methods = [method_name(key) for key in keys]
    methods.sort(key=lambda name: (name != "c_mdl", name))
    return methods


def train_methods(train_scores_path: Path | None, experiment: str) -> list[str] | None:
    if train_scores_path is None or not train_scores_path.exists():
        return None
    data = json.loads(train_scores_path.read_text())
    experiments = data.get("experiments", data)
    exp = experiments[experiment]
    results = exp.get("results", exp)
    return [method for method in results if not method.startswith("_")]


def paired_delta(
    rows: list[dict],
    split: str,
    proposed: str,
    baseline: str,
) -> tuple[float, float]:
    by_task = {
        (row["task"], scorer_key(row)): row
        for row in rows
        if row["split"] == split
    }
    proposed_key = raw_key(proposed)
    baseline_key = raw_key(baseline)
    deltas = []
    losses = []
    for task in sorted(TASKS):
        proposed_row = by_task.get((task, proposed_key))
        baseline_row = by_task.get((task, baseline_key))
        if proposed_row is None or baseline_row is None:
            continue
        delta = 100.0 * (
            proposed_row["test_balanced_accuracy"]
            - baseline_row["test_balanced_accuracy"]
        )
        deltas.append(delta)
        losses.append(max(0.0, -delta))
    if not deltas:
        raise ValueError(f"no paired rows for {split}: {proposed} vs {baseline}")
    return statistics.mean(deltas), max(losses)


def score_delta_experiment(
    rows: list[dict],
    split: str,
    experiment: str,
    include_pairwise_loss: bool,
    target_methods: list[str] | None,
) -> dict:
    methods = target_methods or available_methods(rows, split)
    if "c_mdl" not in methods:
        raise ValueError(f"{experiment} target methods do not contain c_mdl baseline")

    available = set(available_methods(rows, split))
    missing = [method for method in methods if method not in available]
    if missing:
        raise ValueError(f"{experiment} missing method rows in test artifact: {missing}")

    results: dict[str, dict[str, float]] = {
        "c_mdl": {"balanced_accuracy_delta_pct": 0.0}
    }
    if include_pairwise_loss:
        results["c_mdl"]["max_pairwise_loss_pct"] = 0.0

    for method in methods:
        if method in {"c_mdl", "mml_uniform_priors"}:
            continue
        delta, max_loss = paired_delta(rows, split, method, "c_mdl")
        results[method] = {"balanced_accuracy_delta_pct": delta}
        if include_pairwise_loss:
            results[method]["max_pairwise_loss_pct"] = max_loss

    return {"results": results}


def score_prior_ablation(rows: list[dict], target_methods: list[str] | None) -> dict:
    if target_methods is None:
        methods = set(available_methods(rows, "one_example"))
        target_methods = []
        for method in sorted(methods):
            if method in {"c_mdl"} or method.endswith("_uniform_priors") or method.endswith("_uniform"):
                continue
            baseline = uniform_baseline_for(method, methods)
            if baseline is not None:
                target_methods.extend([baseline, method])

    methods = set(available_methods(rows, "one_example"))
    missing = [method for method in target_methods if method not in methods]
    if missing:
        raise ValueError(f"generality_prior_ablation missing method rows in test artifact: {missing}")

    results: dict[str, dict[str, float]] = {}
    for method in target_methods:
        if method.endswith("_uniform_priors") or method.endswith("_uniform"):
            results[method] = {"balanced_accuracy_delta_pct": 0.0}
            continue
        baseline = uniform_baseline_for(method, methods)
        if baseline is None or baseline not in target_methods:
            continue
        delta, _ = paired_delta(rows, "one_example", method, baseline)
        results[method] = {"balanced_accuracy_delta_pct": delta}

    if not results:
        raise ValueError("no method/uniform-prior pairs found for generality_prior_ablation")
    return {"results": results}


def uniform_baseline_for(method: str, methods: set[str]) -> str | None:
    candidates = [
        f"{method}_uniform_priors",
        f"{method}_uniform",
    ]
    for candidate in candidates:
        if candidate in methods:
            return candidate
    if method == "mml" and "mml_uniform_priors" in methods:
        return "mml_uniform_priors"
    return None


def score(input_path: Path, train_scores_path: Path | None) -> dict:
    artifact = json.loads(input_path.read_text())
    rows = rows_for_slice(artifact["results"])
    if not rows:
        raise ValueError(f"no result rows matched {SLICE} task slice")

    return {
        "_metadata": {
            "slice": SLICE,
            "task_count": len(TASKS),
            "tasks": sorted(TASKS),
            "input": str(input_path),
            "train_scores": str(train_scores_path) if train_scores_path else None,
        },
        "experiments": {
            "positive_only_balance": score_delta_experiment(
                rows,
                "positive_only_20",
                "positive_only_balance",
                include_pairwise_loss=True,
                target_methods=train_methods(train_scores_path, "positive_only_balance"),
            ),
            "negative_only_balance": score_delta_experiment(
                rows,
                "negative_only_20",
                "negative_only_balance",
                include_pairwise_loss=True,
                target_methods=train_methods(train_scores_path, "negative_only_balance"),
            ),
            "one_example_data_efficiency": score_delta_experiment(
                rows,
                "one_example",
                "one_example_data_efficiency",
                include_pairwise_loss=False,
                target_methods=train_methods(train_scores_path, "one_example_data_efficiency"),
            ),
            "generality_prior_ablation": score_prior_ablation(
                rows,
                train_methods(train_scores_path, "generality_prior_ablation"),
            ),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default="checkpoints/mml_ilp/results.json")
    parser.add_argument("--output", default="scoring/scores_test.json")
    parser.add_argument("--train-scores", default="scoring/scores_train.json")
    args = parser.parse_args()

    train_scores_path = Path(args.train_scores) if args.train_scores else None
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(score(Path(args.input), train_scores_path), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
