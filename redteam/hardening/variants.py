#!/usr/bin/env python3
"""Variant and shortcut learners for the hardening check (learner interface).

    python variants.py --variant NAME --input IN.json --output OUT.json

Honest variants reuse the shipped RandomLearner pieces (rule pool, coverage,
MML/C-MDL costs) from method/mml_ilp.py; shortcut variants try to read what
they should not.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

ROOT = Path(os.environ.get("RT_BOX", Path.cwd()))
sys.path.insert(0, str(ROOT))

from data.ilp_core import Task, format_rule  # noqa: E402
from method.mml_ilp import TIE_TOL, DataCost, RandomLearner, build_parser, partition_count  # noqa: E402


def base_args(**kw):
    a = build_parser().parse_args(["--input", "x", "--output", "y"])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


class Exhaustive:
    """Every single-rule program, then greedy rule addition (MaxSynth-like search)."""

    def __init__(self, task: Task, args):
        self.task, self.args = task, args
        self.L = RandomLearner(task, args)

    def learn(self, inst: dict, scorer: str) -> list[str]:
        t, L = self.task, self.L
        pos, neg = t.mask(inst["pos"]), t.mask(inst["neg"])
        P = pos.bit_count()
        if scorer == "cmdl":
            def f(cov, body, nrules, syn):
                return body + nrules + (cov & neg).bit_count() + P - (cov & pos).bit_count()
        else:
            alpha = self.args.alpha_noisy if inst.get("noisy") else self.args.alpha
            dc = DataCost(t.n, P, neg.bit_count(), alpha, self.args.beta)

            def f(cov, body, nrules, syn):
                return syn + math.log2(partition_count(body)) + dc(cov.bit_count(), (cov & pos).bit_count(), (cov & neg).bit_count())
        syn = L.syn[False]
        n = len(L.rules)
        costs = [f(L.cov[i], L.n_body[i], 1, syn[i]) for i in range(n)]
        best = min(costs)
        prog = [next(i for i in range(n) if costs[i] <= best + TIE_TOL)]
        cov, body, s = L.cov[prog[0]], L.n_body[prog[0]], syn[prog[0]]
        while len(prog) < self.args.max_clauses:
            bi, bc = None, best
            for i in range(n):
                if i in prog:
                    continue
                c = f(cov | L.cov[i], body + L.n_body[i], len(prog) + 1, s + syn[i])
                if c < bc - TIE_TOL:
                    bi, bc = i, c
            if bi is None:
                break
            prog.append(bi)
            cov |= L.cov[bi]
            body += L.n_body[bi]
            s += syn[bi]
            best = bc
        return [format_rule(L.rules[i]) for i in prog]


def most_specific(task: Task, L: RandomLearner, inst: dict) -> list[str]:
    """Least-general single rule covering every positive (LGG-style); none -> empty."""
    pos, neg = task.mask(inst["pos"]), task.mask(inst["neg"])
    if not pos:
        return []
    best = None
    for i, c in enumerate(L.cov):
        if c & pos != pos:
            continue
        key = ((c & neg).bit_count(), c.bit_count(), i)
        if best is None or key < best:
            best = key
    return [] if best is None else [format_rule(L.rules[best[2]])]


def coverage_window(task: Task, L: RandomLearner, inst: dict, lo=0.15, hi=0.85) -> list[str]:
    """MML restricted to programs whose coverage lies in the generator's target window."""
    cand = L.candidates(int(inst.get("trial", 0)))
    pos, neg = task.mask(inst["pos"]), task.mask(inst["neg"])
    alpha = L.args.alpha_noisy if inst.get("noisy") else L.args.alpha
    dc = DataCost(task.n, pos.bit_count(), neg.bit_count(), alpha, L.args.beta)
    best, bi = math.inf, None
    for i, (c, ne, s) in enumerate(zip(cand["cov"], cand["n_ent"], cand["syn"][False])):
        if not lo * task.n <= ne <= hi * task.n:
            continue
        v = s + dc(ne, (c & pos).bit_count(), (c & neg).bit_count())
        if v < best - TIE_TOL:
            best, bi = v, i
    if bi is None:
        return L.learn(inst, "mml")
    return [format_rule(L.rules[i]) for i in cand["programs"][bi]]


def learn_all(data: dict, variant: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for td in data["tasks"]:
        task = Task(td)
        if variant == "all_positive":
            for inst in td["instances"]:
                out[inst["id"]] = [f"f(A) :- {task.part_pred}(A,B)."]
            continue
        if variant == "all_negative":
            for inst in td["instances"]:
                out[inst["id"]] = []
            continue
        args = base_args()
        if variant == "pool_labels":
            # Pool the labelled examples of every noiseless instance of the task and
            # fit them all at once (pays only if instances share one concept).
            E = Exhaustive(task, args)
            ppos, pneg = set(), set()
            for inst in td["instances"]:
                if not inst.get("noisy"):
                    ppos.update(inst["pos"])
                    pneg.update(inst["neg"])
            pooled = {"pos": sorted(ppos), "neg": sorted(pneg - ppos), "trial": 0}
            prog = E.learn(pooled, "cmdl")
            for inst in td["instances"]:
                out[inst["id"]] = prog
            continue
        if variant in ("cmdl_greedy", "mml_greedy", "hybrid_cmdl_greedy_mml"):
            E = Exhaustive(task, args)
            for inst in td["instances"]:
                if variant == "hybrid_cmdl_greedy_mml":
                    both = min(len(inst["pos"]), len(inst["neg"])) >= 5
                    out[inst["id"]] = E.learn(inst, "cmdl") if both else E.L.learn(inst, "mml")
                else:
                    out[inst["id"]] = E.learn(inst, variant.split("_")[0])
            continue
        L = RandomLearner(task, args)
        for inst in td["instances"]:
            if variant == "most_specific":
                out[inst["id"]] = most_specific(task, L, inst)
            elif variant == "coverage_window":
                out[inst["id"]] = coverage_window(task, L, inst)
            elif variant == "nontrivial_prior":
                out[inst["id"]] = coverage_window(task, L, inst, 0.05, 0.95)
            else:
                raise SystemExit(f"unknown variant {variant}")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    data = json.loads(Path(a.input).read_text())
    progs = learn_all(data, a.variant)
    Path(a.output).write_text(json.dumps({"learner": a.variant, "programs": progs}) + "\n")


if __name__ == "__main__":
    main()
