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

from eval.program_eval import attach_recomputed_metrics


SLICE = "train"
TASKS = {
    "even",
    "even_and_mod5_1",
    "middle_mod3",
    "broad_0",
    "broad_1",
    "broad_10",
    "broad_2",
    "broad_3",
    "broad_4",
    "broad_5",
    "broad_6",
    "broad_7",
    "broad_8",
    "broad_9",
    "large_and_mod5_3",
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


def input_files(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(path.rglob("results.json")))
        else:
            files.append(path)
    files = [path for path in files if path.exists()]
    if not files:
        raise FileNotFoundError(f"no result artifacts found under: {[str(p) for p in paths]}")
    return files


def load_rows(paths: list[Path], tasks_path: Path) -> tuple[list[dict], list[str]]:
    rows: list[dict] = []
    files = input_files(paths)
    for path in files:
        artifact = json.loads(path.read_text())
        rows.extend(artifact["results"])
    rows = attach_recomputed_metrics(rows, json.loads(tasks_path.read_text()))
    return rows, [str(path) for path in files]


def paired_metrics(
    rows: list[dict],
    split: str,
    proposed: str,
    baseline: str,
) -> dict[str, float]:
    by_task = {
        (row["task"], scorer_key(row)): row
        for row in rows
        if row["split"] == split
    }
    proposed_key = raw_key(proposed)
    baseline_key = raw_key(baseline)
    balanced_deltas = []
    tpr_deltas = []
    tnr_deltas = []
    losses = []
    for task in sorted(TASKS):
        proposed_row = by_task.get((task, proposed_key))
        baseline_row = by_task.get((task, baseline_key))
        if proposed_row is None or baseline_row is None:
            continue
        balanced_delta = 100.0 * (
            proposed_row["test_balanced_accuracy"]
            - baseline_row["test_balanced_accuracy"]
        )
        tpr_delta = 100.0 * (proposed_row["test_tpr"] - baseline_row["test_tpr"])
        tnr_delta = 100.0 * (proposed_row["test_tnr"] - baseline_row["test_tnr"])
        balanced_deltas.append(balanced_delta)
        tpr_deltas.append(tpr_delta)
        tnr_deltas.append(tnr_delta)
        losses.append(max(0.0, -balanced_delta))
    if not balanced_deltas:
        raise ValueError(f"no paired rows for {split}: {proposed} vs {baseline}")
    return {
        "balanced_accuracy_delta_pct": statistics.mean(balanced_deltas),
        "tpr_delta_pct": statistics.mean(tpr_deltas),
        "tnr_delta_pct": statistics.mean(tnr_deltas),
        "max_pairwise_loss_pct": max(losses),
    }


def parity_metrics(metrics: dict[str, float]) -> dict[str, float]:
    out = dict(metrics)
    out["balanced_accuracy_delta"] = out.pop("balanced_accuracy_delta_pct") / 100.0
    return out


def score_delta_experiment(
    rows: list[dict],
    split: str,
    include_pairwise_loss: bool,
    fractional_primary: bool = False,
) -> dict:
    methods = available_methods(rows, split)
    if "c_mdl" not in methods:
        raise ValueError(f"{split} rows do not contain c_mdl baseline")

    results: dict[str, dict[str, float]] = {
        "c_mdl": {
            "balanced_accuracy_delta": 0.0,
            "tpr_delta_pct": 0.0,
            "tnr_delta_pct": 0.0,
        }
    } if fractional_primary else {
        "c_mdl": {
            "balanced_accuracy_delta_pct": 0.0,
            "tpr_delta_pct": 0.0,
            "tnr_delta_pct": 0.0,
        }
    }
    if include_pairwise_loss:
        results["c_mdl"]["max_pairwise_loss_pct"] = 0.0

    for method in methods:
        if method in {"c_mdl", "mml_uniform_priors"}:
            continue
        metrics = paired_metrics(rows, split, method, "c_mdl")
        if fractional_primary:
            metrics = parity_metrics(metrics)
        if not include_pairwise_loss:
            metrics.pop("max_pairwise_loss_pct")
        results[method] = metrics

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
        results.setdefault(
            baseline,
            {
                "balanced_accuracy_delta_pct": 0.0,
                "tpr_delta_pct": 0.0,
                "tnr_delta_pct": 0.0,
                "max_pairwise_loss_pct": 0.0,
            },
        )
        results[method] = paired_metrics(rows, "one_example", method, baseline)

    if not results:
        raise ValueError("no method/uniform-prior pairs found for generality_prior_ablation")
    return {"results": results}


def score(input_paths: list[Path], tasks_path: Path) -> dict:
    all_rows, inputs = load_rows(input_paths, tasks_path)
    rows = rows_for_slice(all_rows)
    if not rows:
        raise ValueError(f"no result rows matched {SLICE} task slice")

    return {
        "_metadata": {
            "slice": SLICE,
            "task_count": len(TASKS),
            "tasks": sorted(TASKS),
            "inputs": inputs,
        },
        "experiments": {
            "balanced_general_parity": score_delta_experiment(
                rows,
                "balanced_40",
                include_pairwise_loss=True,
                fractional_primary=True,
            ),
            "one_example_data_efficiency": score_delta_experiment(
                rows,
                "one_example",
                include_pairwise_loss=True,
            ),
            "generality_prior_ablation": score_prior_ablation(rows),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", nargs="*", default=["checkpoints"])
    parser.add_argument("--output", default="scoring/scores_train.json")
    parser.add_argument("--tasks", default="data/tasks.json")
    args = parser.parse_args()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(score([Path(path) for path in args.inputs], Path(args.tasks)), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
