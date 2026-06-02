#!/usr/bin/env python3
"""Paper baseline runner: C-MDL selection over the same generated programs."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from method.mml_ilp_core import learn_one


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="data/tasks.json")
    parser.add_argument("--output", default="checkpoints/cmdl/results.json")
    parser.add_argument("--splits", default="positive_only_20,negative_only_20,one_example,balanced_40")
    parser.add_argument("--random-programs", type=int, default=10000)
    parser.add_argument("--max-rule-size", type=int, default=4)
    parser.add_argument("--max-clauses", type=int, default=5)
    parser.add_argument("--alpha", type=float, default=1_000_000.0)
    parser.add_argument("--beta", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()

    data = json.loads(Path(args.tasks).read_text())
    split_names = [s.strip() for s in args.splits.split(",") if s.strip()]
    rows = []
    for task in data["tasks"]:
        for split_name in split_names:
            rows.append(learn_one(task, split_name, "cmdl", args))

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({
        "algorithm": "C-MDL baseline over RANDOMLEARNER candidates",
        "parameters": vars(args),
        "results": rows,
    }, indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
