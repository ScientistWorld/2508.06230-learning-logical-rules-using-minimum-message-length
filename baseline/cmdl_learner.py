#!/usr/bin/env python3
"""C-MDL baseline learner (Hocquette et al. 2024 cost) with random-program search.

Scores T random programs (1..MaxClauses distinct rules drawn from every rule
of body size 1..MaxSize in the task's bias) by

    C-MDL(h) = size(h) + fp(h) + fn(h)        (size counts head + body literals)

and returns the minimum (ties broken by candidate order).  The candidate
stream (rule pool and random programs, seeded per task and trial) is the same
one the shipped MML learner scores, so the two are compared on identical
candidates as in the paper's RandomLearner experiments.

Usage: python -m baseline.cmdl_learner --input instances.json --output programs.json
Imports only data/ (problem utilities), never method/.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.ilp_core import Task, format_rule, random_programs, rule_coverage, rule_pool, stable_seed


def learn_task(task_data: dict, args: argparse.Namespace) -> dict[str, list[str]]:
    task = Task(task_data)
    rng = random.Random(stable_seed(args.seed, task.name, "pool"))
    rules = rule_pool(task, rng, args.max_rules_per_size, args.max_rule_size)
    cov = [rule_coverage(task, r) for r in rules]
    trials: dict[int, tuple] = {}
    out = {}
    for inst in task_data["instances"]:
        trial = int(inst.get("trial", 0))
        if trial not in trials:
            prng = random.Random(stable_seed(args.seed, task.name, "trial", trial))
            progs = random_programs(rules, prng, args.random_programs, args.max_clauses)
            covs, sizes = [], []
            for p in progs:
                c = 0
                for i in p:
                    c |= cov[i]
                covs.append(c)
                sizes.append(sum(len(rules[i][1]) + 1 for i in p))
            trials[trial] = (progs, covs, sizes)
        progs, covs, sizes = trials[trial]
        pos = task.mask(inst["pos"])
        neg = task.mask(inst["neg"])
        n_pos = pos.bit_count()
        best_i, best = 0, None
        for i, (c, s) in enumerate(zip(covs, sizes)):
            cost = s + (c & neg).bit_count() + n_pos - (c & pos).bit_count()
            if best is None or cost < best:
                best_i, best = i, cost
        out[inst["id"]] = [format_rule(rules[i]) for i in progs[best_i]]
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--random-programs", type=int, default=10_000)
    parser.add_argument("--max-rule-size", type=int, default=4)
    parser.add_argument("--max-rules-per-size", type=int, default=10_000)
    parser.add_argument("--max-clauses", type=int, default=5)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    data = json.loads(Path(args.input).read_text())
    programs: dict[str, list[str]] = {}
    for t in data["tasks"]:
        programs.update(learn_task(t, args))
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"learner": "RandomLearner/cmdl (baseline)", "parameters": vars(args), "programs": programs}) + "\n")
    print(f"wrote {out} ({len(programs)} programs)")


if __name__ == "__main__":
    main()
