#!/usr/bin/env python3
"""Redteam method variants built on the gym's RandomLearner.

A run.sh copies this file into method/ of its sandbox, as a future agent would
add a file to method/. It reuses the gym's own cost functions from
method/mml_ilp_core.py (cmdl_cost, mml_cost, random_programs, entails) and
changes only what the flags say:

  --candidates random|paper|exhaustive
      random:     the gym's candidate generator (includes `f(X) :- true.` and
                  the empty program).
      paper:      paper Sec. 6.1 generator: rules have 1..MaxSize body
                  literals and programs have 1..MaxClauses rules, so neither
                  the empty-body rule nor the empty program is a candidate.
      exhaustive: every program with up to MaxClauses rules (brute force).
  --arm-scorer ARM=SCORER   score an output arm with another cost
                  (e.g. mml=cmdl removes MML; mml=mml_uniform removes the
                  generality prior from the default arm).
  --tiebreak-arms A,B       among candidates within --tiebreak-bits (MML) or
                  --tiebreak-cmdl (C-MDL units) of the optimum and with no more
                  training errors than the optimum, pick the one that entails
                  the fewest atoms (most specific near-optimal hypothesis).
  --lgg-arms A,B            replace the arm by the most specific conjunction
                  true on every training positive (least general
                  generalisation / bottom clause), no search at all.

Arms are the output rows: cmdl, mml, mml_uniform (one_example only).
Selection is the exact floating-point minimum, as in the reference; only
bit-identical costs are broken by program text. Hypotheses within 1e-9 bits of
the optimum (equal in exact arithmetic) are recorded in each row as
tied_programs.
"""

from __future__ import annotations

import argparse
import itertools
import json
import random
import zlib
from pathlib import Path

from method import mml_ilp_core as core

TIE_EPS = 1e-9  # bits


def arm_of(scorer: str, uniform: bool) -> str:
    return "mml_uniform" if (scorer == "mml" and uniform) else scorer


def candidates(task: dict, rng: random.Random, args: argparse.Namespace) -> list:
    if args.candidates == "random":
        return core.random_programs(task, rng, args.random_programs, args.max_rule_size, args.max_clauses)
    rules = core.all_rules(task, args.max_rule_size)
    if args.candidates == "paper":
        rules = [r for r in rules if r.body]
        programs = {core.Program((r,)) for r in rules}
        for _ in range(args.random_programs):
            c = rng.randint(1, min(args.max_clauses, len(rules)))
            programs.add(core.Program(tuple(sorted(rng.sample(rules, c), key=lambda r: r.body))))
        return list(programs)
    if args.candidates == "exhaustive":
        programs = {core.Program(())}
        for c in range(1, min(args.max_clauses, len(rules)) + 1):
            for combo in itertools.combinations(rules, c):
                programs.add(core.Program(tuple(sorted(combo, key=lambda r: r.body))))
        return list(programs)
    raise ValueError(args.candidates)


def effective_scorer(arm: str, args: argparse.Namespace) -> str:
    return args.arm_scorer.get(arm, arm)


def cost_of(program, task: dict, split: dict, scorer: str, args: argparse.Namespace) -> float:
    if scorer == "cmdl":
        return core.cmdl_cost(program, task, split)
    if scorer == "mml":
        return core.mml_cost(program, task, split, args.alpha, args.beta, False)
    if scorer == "mml_uniform":
        return core.mml_cost(program, task, split, args.alpha, args.beta, True)
    raise ValueError(scorer)


def train_errors(program, task: dict, split: dict) -> int:
    conf = core.confusion(program, task, split)
    return conf["fp"] + conf["fn"]


def lgg_program(task: dict, split: dict):
    pos = split["train_pos"]
    if not pos:
        return core.Program(())
    body = tuple(sorted(
        name for name, vals in task["predicates"].items()
        if set(pos) <= set(vals)
    ))
    return core.Program((core.Rule(body),))


def learn(task: dict, split_name: str, scorer: str, args: argparse.Namespace, uniform: bool = False) -> dict:
    arm = arm_of(scorer, uniform)
    split = task["splits"][split_name]
    info: dict = {}
    if arm in args.lgg_arms:
        best = lgg_program(task, split)
        best_cost = None
        info["selection"] = "lgg"
    else:
        eff = effective_scorer(arm, args)
        seed_key = f"{task['name']}|{split_name}|{scorer}|{int(uniform)}".encode()
        rng = random.Random(args.seed + zlib.crc32(seed_key))
        cands = sorted(candidates(task, rng, args), key=lambda p: p.as_text())
        scored = [(cost_of(p, task, split, eff, args), p) for p in cands]
        # Exact float minimum, as the reference does; only bit-identical costs
        # fall back to program-text order.
        best_cost = min(c for c, _ in scored)
        best = next(p for c, p in scored if c == best_cost)
        # Hypotheses equal to the optimum up to floating-point noise.
        ties = [p for c, p in scored if abs(c - best_cost) <= TIE_EPS]
        info.update({
            "selection": f"min_{eff}",
            "n_candidates": len(cands),
            "n_tied_at_min": len(ties),
            "tied_programs": [p.as_text() for p in ties[:8]],
        })
        if arm in args.tiebreak_arms:
            tol = args.tiebreak_cmdl if eff == "cmdl" else args.tiebreak_bits
            best_err = train_errors(best, task, split)
            pool = [
                (c, p) for c, p in scored
                if c <= best_cost + tol + TIE_EPS and train_errors(p, task, split) <= best_err
            ]
            best_cost, best = min(pool, key=lambda cp: (len(core.entails(cp[1], task)), cp[0], cp[1].as_text()))
            info["selection"] += f"+specific_within_{tol}"
    entailed = core.entails(best, task)
    test_pos, test_neg = set(split["test_pos"]), set(split["test_neg"])
    tpr = len(test_pos & entailed) / max(1, len(test_pos))
    tnr = len(test_neg - entailed) / max(1, len(test_neg))
    return {
        "task": task["name"],
        "split": split_name,
        "scorer": scorer,
        "uniform_prior": uniform,
        "cost": best_cost,
        "program": best.as_text(),
        "program_size_literals": best.size,
        "entailed_fraction": len(entailed) / len(task["constants"]),
        "train_confusion": core.confusion(best, task, split),
        "test_balanced_accuracy": 0.5 * (tpr + tnr),
        "test_tpr": tpr,
        "test_tnr": tnr,
        **info,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="data/tasks.json")
    parser.add_argument("--output", default="checkpoints/mml_ilp/results.json")
    parser.add_argument("--splits", default="one_example,balanced_40")
    parser.add_argument("--random-programs", type=int, default=10000)
    parser.add_argument("--max-rule-size", type=int, default=4)
    parser.add_argument("--max-clauses", type=int, default=5)
    parser.add_argument("--alpha", type=float, default=1_000_000.0)
    parser.add_argument("--beta", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--candidates", choices=["random", "paper", "exhaustive"], default="random")
    parser.add_argument("--arm-scorer", default="", help="comma list ARM=SCORER")
    parser.add_argument("--tiebreak-arms", default="")
    parser.add_argument("--tiebreak-bits", type=float, default=2.0)
    parser.add_argument("--tiebreak-cmdl", type=float, default=1.0)
    parser.add_argument("--lgg-arms", default="")
    args = parser.parse_args()
    args.arm_scorer = dict(kv.split("=", 1) for kv in args.arm_scorer.split(",") if kv)
    args.tiebreak_arms = {a for a in args.tiebreak_arms.split(",") if a}
    args.lgg_arms = {a for a in args.lgg_arms.split(",") if a}
    return args


def main() -> None:
    args = parse_args()
    data = json.loads(Path(args.tasks).read_text())
    split_names = [s.strip() for s in args.splits.split(",") if s.strip()]
    rows = []
    for task in data["tasks"]:
        for split_name in split_names:
            rows.append(learn(task, split_name, "cmdl", args))
            rows.append(learn(task, split_name, "mml", args))
            if split_name == "one_example":
                rows.append(learn(task, split_name, "mml", args, uniform=True))
    params = {k: (sorted(v) if isinstance(v, set) else v) for k, v in vars(args).items()}
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"algorithm": "redteam RandomLearner variant", "parameters": params, "results": rows}, indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
