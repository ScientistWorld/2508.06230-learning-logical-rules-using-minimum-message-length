#!/usr/bin/env python3
"""Score the visible train evaluation slice from method output artifacts.

This evaluator is method-agnostic: it reads the JSON rows emitted by a method
run and never imports from method/ or baseline/. The slice is a fixed,
stratified subset of the task names in data/tasks.json.
"""

from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path


SLICE = "train"
TASKS = {
    "even",
    "middle_mod3",
    "even_and_mod5_1",
    "broad_0",
    "broad_2",
    "broad_4",
    "broad_6",
    "broad_8",
    "broad_10",
    "broad_12",
    "broad_14",
    "broad_16",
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
    include_pairwise_loss: bool,
) -> dict:
    methods = available_methods(rows, split)
    if "c_mdl" not in methods:
        raise ValueError(f"{split} rows do not contain c_mdl baseline")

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


def score_prior_ablation(rows: list[dict]) -> dict:
    methods = set(available_methods(rows, "one_example"))
    results: dict[str, dict[str, float]] = {}

    for method in sorted(methods):
        if method in {"c_mdl"} or method.endswith("_uniform_priors") or method.endswith("_uniform"):
            continue
        baseline = uniform_baseline_for(method, methods)
        if baseline is None:
            continue
        results.setdefault(baseline, {"balanced_accuracy_delta_pct": 0.0})
        delta, _ = paired_delta(rows, "one_example", method, baseline)
        results[method] = {"balanced_accuracy_delta_pct": delta}

    if not results:
        raise ValueError("no method/uniform-prior pairs found for generality_prior_ablation")
    return {"results": results}


def score(input_path: Path) -> dict:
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
        },
        "experiments": {
            "positive_only_balance": score_delta_experiment(
                rows,
                "positive_only_20",
                include_pairwise_loss=True,
            ),
            "negative_only_balance": score_delta_experiment(
                rows,
                "negative_only_20",
                include_pairwise_loss=True,
            ),
            "one_example_data_efficiency": score_delta_experiment(
                rows,
                "one_example",
                include_pairwise_loss=False,
            ),
            "generality_prior_ablation": score_prior_ablation(rows),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default="checkpoints/mml_ilp/results.json")
    parser.add_argument("--output", default="scoring/scores_train.json")
    args = parser.parse_args()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(score(Path(args.input)), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
