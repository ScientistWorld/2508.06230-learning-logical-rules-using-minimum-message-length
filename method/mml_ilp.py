#!/usr/bin/env python3
"""MML (and C-MDL) RANDOMLEARNER for the relational ILP tasks.

Implements Sharma et al. (2025), "Learning Logical Rules Using Minimum Message
Length", Sections 4-6.1:

* hypothesis cost  C(h) = syntax(h) + theta(h) + coverage(h)
  - syntax = log part(#body literals) + sum_r [predicates(r) + vars(r)]
    with predicates(r) = -log ord(r) - sum_p log(o_p / |HB|)   (generality prior)
    or  -log ord(r) + |body(r)| log K                           (uniform prior)
  - theta  = MML87 cost of theta+ and theta- under a Beta(alpha, beta) prior
  - coverage = -log P(N+), P(N+) = r^d (1-r)^(|E|-d), d = |N+ - |E+||,
    r = beta / (alpha + beta)
* examples cost  C(E|h) = atoms(E|h) + labels(E|h)
  - atoms  = log C(|e(h)|, tp+fp) + log C(|not e(h)|, tn+fn)
  - labels = -log[theta+^tp (1-theta+)^fp theta-^tn (1-theta-)^fn]
* C-MDL(h) = size(det(h)) + fp + fn  (size counts head and body literals)
* RANDOMLEARNER: for every body size 1..MaxSize generate up to I rules of the
  bias, then T random programs of 1..MaxClauses distinct rules; score each and
  return the minimum (ties broken by candidate order).

Usage (the learner interface used by scripts/learners/*.sh):

    python -m method.mml_ilp --input instances.json --output programs.json \
        --scorer mml|mml_uniform|cmdl
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from functools import lru_cache
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.ilp_core import (
    Task,
    format_rule,
    random_programs,
    rule_coverage,
    rule_pool,
    stable_seed,
)

LOG2E = math.log2(math.e)
TIE_TOL = 1e-9


# ---------------------------------------------------------------------------
# Message-length components
# ---------------------------------------------------------------------------


@lru_cache(maxsize=None)
def partition_count(n: int) -> int:
    dp = [1] + [0] * n
    for i in range(1, n + 1):
        for j in range(i, n + 1):
            dp[j] += dp[j - i]
    return dp[n]


def multiset_orderings(symbols: list[str]) -> int:
    out = math.factorial(len(symbols))
    for s in set(symbols):
        out //= math.factorial(symbols.count(s))
    return out


@lru_cache(maxsize=None)
def var_combinations(n_part: int, n_unary: int, n_binary: int, max_vars: int) -> int:
    """Number of connected variable arrangements for a rule's predicate symbols.

    The head variable fills every example-typed slot.  The part-typed slots
    (one per part/unary literal, two per binary literal) are filled with at
    most ``max_vars - 1`` part variables, counted up to renaming
    (restricted-growth strings).  An arrangement counts only if every part
    variable is linked to the head through part-predicate or binary literals.
    """
    slots = ["p"] * n_part + ["b0", "b1"] * n_binary + ["u"] * n_unary
    m = len(slots)
    limit = max_vars - 1
    count = 0

    def rec(i: int, assign: list[int], nvars: int) -> None:
        nonlocal count
        if i == m:
            connected = {assign[k] for k in range(n_part)}
            changed = True
            while changed:
                changed = False
                for b in range(n_binary):
                    x, y = assign[n_part + 2 * b], assign[n_part + 2 * b + 1]
                    if (x in connected) != (y in connected):
                        connected.update((x, y))
                        changed = True
            if set(assign) <= connected:
                count += 1
            return
        for v in range(min(nvars + 1, limit)):
            assign.append(v)
            rec(i + 1, assign, max(nvars, v + 1))
            assign.pop()

    rec(0, [], 0)
    return max(count, 1)


def rule_syntax_cost(task: Task, rule, uniform_prior: bool) -> float:
    """predicates(r) + vars(r) for one rule (bits)."""
    _, lits = rule
    symbols = [p for p, _ in lits]
    cost = -math.log2(multiset_orderings(symbols))
    if uniform_prior:
        k = 1 + len(task.unary) + len(task.binary)
        cost += len(symbols) * math.log2(k)
    else:
        for p in symbols:
            cost -= math.log2(task.pred_counts[p] / task.n_facts)
    n_part = sum(1 for p in symbols if p == task.part_pred)
    n_binary = sum(1 for p in symbols if p in task.binary)
    n_unary = len(symbols) - n_part - n_binary
    cost += math.log2(var_combinations(n_part, n_unary, n_binary, task.max_vars))
    return cost


def beta_log2_pdf(theta: float, alpha: float, beta: float) -> float:
    log_norm = math.lgamma(alpha + beta) - math.lgamma(alpha) - math.lgamma(beta)
    return (log_norm + (alpha - 1) * math.log(theta) + (beta - 1) * math.log1p(-theta)) * LOG2E


@lru_cache(maxsize=None)
def mml87(successes: int, failures: int, alpha: float, beta: float) -> tuple[float, float]:
    """Wallace-Freeman (MML87) binomial estimate and parameter cost in bits.

    theta = (s + alpha - 1/2) / (n + alpha + beta - 1); cost = -log h(theta)
    + 1/2 log F(theta) + 1/2 log(kappa_1 e), kappa_1 = 1/12, F = n/(theta(1-theta)).
    No parameter is sent when no example uses it (n = 0); negative costs
    (where the approximation breaks down for very concentrated priors) are
    clamped to zero.
    """
    n = successes + failures
    theta = (successes + alpha - 0.5) / (n + alpha + beta - 1.0)
    theta = min(max(theta, 0.5 + 1e-12), 1.0 - 1e-15)
    if n == 0:
        return theta, 0.0
    fisher = n / (theta * (1.0 - theta))
    cost = -beta_log2_pdf(theta, alpha, beta) + 0.5 * math.log2(fisher) + 0.5 * math.log2(math.e / 12.0)
    return theta, max(0.0, cost)


class DataCost:
    """Data-dependent part of the MML cost for one training set."""

    def __init__(self, n_instances: int, n_pos: int, n_neg: int, alpha: float, beta: float):
        self.N = n_instances
        self.P = n_pos
        self.Q = n_neg
        self.alpha = alpha
        self.beta = beta
        self.r = beta / (alpha + beta)
        self.lf = [0.0] * (n_instances + 2)
        for k in range(2, n_instances + 2):
            self.lf[k] = self.lf[k - 1] + math.log2(k)
        self.cache: dict[tuple[int, int, int], float] = {}

    def log2comb(self, n: int, k: int) -> float:
        if k < 0 or k > n:
            return math.inf
        return self.lf[n] - self.lf[k] - self.lf[n - k]

    def __call__(self, n_ent: int, tp: int, fp: int) -> float:
        key = (n_ent, tp, fp)
        hit = self.cache.get(key)
        if hit is not None:
            return hit
        fn = self.P - tp
        tn = self.Q - fp
        th_p, c_p = mml87(tp, fp, self.alpha, self.beta)
        th_m, c_m = mml87(tn, fn, self.alpha, self.beta)
        n = self.P + self.Q
        n_plus = tp + fp
        d = abs(n_plus - self.P)
        coverage = -(d * math.log2(self.r) + (n - d) * math.log2(1.0 - self.r))
        atoms = self.log2comb(n_ent, n_plus) + self.log2comb(self.N - n_ent, tn + fn)
        labels = 0.0
        if tp:
            labels -= tp * math.log2(th_p)
        if fp:
            labels -= fp * math.log2(1.0 - th_p)
        if tn:
            labels -= tn * math.log2(th_m)
        if fn:
            labels -= fn * math.log2(1.0 - th_m)
        total = c_p + c_m + coverage + atoms + labels
        self.cache[key] = total
        return total


# ---------------------------------------------------------------------------
# RANDOMLEARNER
# ---------------------------------------------------------------------------


class RandomLearner:
    def __init__(self, task: Task, args: argparse.Namespace):
        self.task = task
        self.args = args
        rng = random.Random(stable_seed(args.seed, task.name, "pool"))
        self.rules = rule_pool(task, rng, args.max_rules_per_size, args.max_rule_size)
        self.cov = [rule_coverage(task, r) for r in self.rules]
        self.n_body = [len(r[1]) for r in self.rules]
        self.syn = {
            False: [rule_syntax_cost(task, r, False) for r in self.rules],
            True: [rule_syntax_cost(task, r, True) for r in self.rules],
        }
        self._trials: dict[int, dict] = {}

    def candidates(self, trial: int) -> dict:
        hit = self._trials.get(trial)
        if hit is not None:
            return hit
        rng = random.Random(stable_seed(self.args.seed, self.task.name, "trial", trial))
        programs = random_programs(self.rules, rng, self.args.random_programs, self.args.max_clauses)
        covs, n_ent, syn_g, syn_u, size = [], [], [], [], []
        for prog in programs:
            c = 0
            body = 0
            sg = su = 0.0
            for i in prog:
                c |= self.cov[i]
                body += self.n_body[i]
                sg += self.syn[False][i]
                su += self.syn[True][i]
            structure = math.log2(partition_count(body))
            covs.append(c)
            n_ent.append(c.bit_count())
            syn_g.append(structure + sg)
            syn_u.append(structure + su)
            size.append(body + len(prog))
        out = {"programs": programs, "cov": covs, "n_ent": n_ent,
               "syn": {False: syn_g, True: syn_u}, "size": size}
        self._trials[trial] = out
        return out

    def learn(self, inst: dict, scorer: str) -> list[str]:
        cand = self.candidates(int(inst.get("trial", 0)))
        pos = self.task.mask(inst["pos"])
        neg = self.task.mask(inst["neg"])
        best_i, best = -1, math.inf
        costs = []
        if scorer == "cmdl":
            n_pos = pos.bit_count()
            for c, size in zip(cand["cov"], cand["size"]):
                tp = (c & pos).bit_count()
                fp = (c & neg).bit_count()
                costs.append(size + fp + (n_pos - tp))
        else:
            uniform = scorer == "mml_uniform"
            alpha = self.args.alpha_noisy if inst.get("noisy") else self.args.alpha
            dcost = DataCost(self.task.n, pos.bit_count(), neg.bit_count(), alpha, self.args.beta)
            for c, n_ent, s in zip(cand["cov"], cand["n_ent"], cand["syn"][uniform]):
                costs.append(s + dcost(n_ent, (c & pos).bit_count(), (c & neg).bit_count()))
        best = min(costs)
        best_i = next(i for i, v in enumerate(costs) if v <= best + TIE_TOL)
        return [format_rule(self.rules[i]) for i in cand["programs"][best_i]]


def _learn_task(payload):
    task_data, args = payload
    task = Task(task_data)
    learner = RandomLearner(task, args)
    return {inst["id"]: learner.learn(inst, args.scorer) for inst in task_data["instances"]}


def run(args: argparse.Namespace) -> dict:
    data = json.loads(Path(args.input).read_text())
    payloads = [(t, args) for t in data["tasks"]]
    programs: dict[str, list[str]] = {}
    if args.workers > 1 and len(payloads) > 1:
        import multiprocessing as mp

        with mp.get_context("fork").Pool(args.workers) as pool:
            for part in pool.imap(_learn_task, payloads):
                programs.update(part)
    else:
        for p in payloads:
            programs.update(_learn_task(p))
    return {"learner": f"RandomLearner/{args.scorer}", "parameters": vars(args), "programs": programs}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--scorer", choices=["mml", "mml_uniform", "cmdl"], default="mml")
    parser.add_argument("--random-programs", type=int, default=10_000)  # T
    parser.add_argument("--max-rule-size", type=int, default=4)  # MaxSize (body literals)
    parser.add_argument("--max-rules-per-size", type=int, default=10_000)  # I
    parser.add_argument("--max-clauses", type=int, default=5)  # MaxClauses
    parser.add_argument("--alpha", type=float, default=1_000_000.0)  # noiseless prior
    parser.add_argument("--alpha-noisy", type=float, default=5_000.0)  # noisy prior
    parser.add_argument("--beta", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--workers", type=int, default=1)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    result = run(args)
    out.write_text(json.dumps(result) + "\n")
    print(f"wrote {out} ({len(result['programs'])} programs, scorer={args.scorer})")


if __name__ == "__main__":
    main()
