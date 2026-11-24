#!/usr/bin/env python3
"""Generator for the relational ILP task suite (visible training split).

Two structured-object families in the style of the paper's Trains and Zendo
benchmarks:

* ``trains`` -- each example is a train of 2-4 cars; every car has a shape,
  length, roof, wheel count and load; ``infront/2`` links consecutive cars.
* ``zendo`` -- each example is a scene of 1-5 pieces; every piece has a colour,
  size, orientation and shape; ``contact/2`` is a symmetric touching relation.

Attribute-value frequencies are drawn per task, so predicate generalities
differ between tasks.  Every learning instance has its own hidden target
program (one rule of body size 2-4, or two rules of body size 2-3) drawn from
the same hypothesis language learners use, so instances of a task share
background knowledge but not concepts.  Targets may cover anywhere from 5% to
95% of the instance space (only near-trivial concepts are excluded).  The
instance space has 600 examples: a 400-example trial pool from which training
sets are drawn and 200 held-out test examples.

For every task and trial the generator emits learning instances matching the
paper's experiments (each with a fresh target):

* ``size_{1,5,10,20,50}`` -- random training sets of that size (data
  efficiency, Q3/Q4); size 1 is drawn 4 times and size 5 twice per trial
  because single small draws are the noisiest;
* ``balance_20_pos{20,16,12,8,4,0}`` -- 20 examples with a fixed number of
  positives (example balance, Q2);
* ``standard`` -- 100 random pool examples (standard tasks, Q1a);
* ``noise_{10,20,30}`` -- 100 random pool examples of which that percentage is
  re-assigned a random label (noise, Q1b).

Only ``rng.random()`` is used, so output is identical across Python versions.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

if __package__ in (None, ""):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data.ilp_core import Task, rule_coverage

FAMILIES = {
    "trains": {
        "part_predicate": "has_car",
        "parts": (2, 4),
        "attributes": {
            "shape": ["rectangle", "u_shaped", "bucket", "hexagon", "ellipse"],
            "length": ["short", "long"],
            "roof": ["no_roof", "flat_roof", "jagged_roof", "peaked_roof", "arc_roof"],
            "wheels": ["two_wheels", "three_wheels"],
            "load": ["circle_load", "triangle_load", "rectangle_load", "diamond_load", "no_load"],
        },
        "binary": ["infront"],
        "symmetric": [],
    },
    "zendo": {
        "part_predicate": "has_piece",
        "parts": (1, 5),
        "attributes": {
            "colour": ["red", "green", "blue"],
            "size": ["small", "medium", "large"],
            "orientation": ["upright", "lhs", "rhs", "strange"],
            "shape": ["pyramid", "block", "wedge"],
        },
        "binary": ["contact"],
        "symmetric": ["contact"],
    },
}

BIAS = {"max_body_literals": 4, "max_vars": 6, "max_rules": 5}
N_EXAMPLES = 600
POOL_SIZE = 400
SIZES = {1: 4, 5: 2, 10: 1, 20: 1, 50: 1}  # size -> draws per trial
BALANCE_POS = [20, 16, 12, 8, 4, 0]
STANDARD_SIZE = 100
NOISE_LEVELS = [10, 20, 30]
COVERAGE_RANGE = (0.05, 0.95)  # only excludes near-trivial concepts
MIN_TEST_PER_CLASS = 5
MIN_POOL_PER_CLASS_BALANCE = 20


def _randint(rng: random.Random, lo: int, hi: int) -> int:
    return lo + int(rng.random() * (hi - lo + 1))


def _choice(rng: random.Random, items: list):
    return items[int(rng.random() * len(items))]


def _weighted(rng: random.Random, items: list, weights: list[float]):
    x = rng.random() * sum(weights)
    for item, w in zip(items, weights):
        x -= w
        if x < 0:
            return item
    return items[-1]


def _shuffle(rng: random.Random, items: list) -> list:
    out = list(items)
    for i in range(len(out) - 1, 0, -1):
        j = int(rng.random() * (i + 1))
        out[i], out[j] = out[j], out[i]
    return out


def _sample(rng: random.Random, items: list, k: int) -> list:
    return sorted(_shuffle(rng, items)[:k])


def build_domain(rng: random.Random, family: str, prefix: str) -> dict:
    spec = FAMILIES[family]
    weights = {
        attr: [0.15 + rng.random() for _ in values]
        for attr, values in spec["attributes"].items()
    }
    examples = [f"{prefix}{i}" for i in range(N_EXAMPLES)]
    part_facts = []
    unary: dict[str, list[str]] = {v: [] for vals in spec["attributes"].values() for v in vals}
    binary: dict[str, list[list[str]]] = {r: [] for r in spec["binary"]}
    lo, hi = spec["parts"]
    for ex in examples:
        parts = [f"{ex}_{j}" for j in range(_randint(rng, lo, hi))]
        for part in parts:
            part_facts.append([ex, part])
            for attr, values in spec["attributes"].items():
                unary[_weighted(rng, values, weights[attr])].append(part)
        if family == "trains":
            for a, b in zip(parts, parts[1:]):
                binary["infront"].append([a, b])
        else:
            for i in range(len(parts)):
                for j in range(i + 1, len(parts)):
                    if rng.random() < 0.3:
                        binary["contact"].append([parts[i], parts[j]])
                        binary["contact"].append([parts[j], parts[i]])
    facts = {spec["part_predicate"]: part_facts, **unary, **binary}
    bias = {
        "head": "f/1",
        "part_predicate": spec["part_predicate"],
        "unary": [v for vals in spec["attributes"].values() for v in vals],
        "binary": list(spec["binary"]),
        "symmetric": list(spec["symmetric"]),
        **BIAS,
    }
    return {"examples": examples, "facts": facts, "bias": bias}


def random_rule(rng: random.Random, task: Task, body_size: int) -> tuple:
    """A random connected rule in which every part variable is constrained."""
    while True:
        lits = [(task.part_pred, ("A", "B"))]
        pvars = ["B"]
        names = "BCDEF"
        while len(lits) < body_size:
            x = rng.random()
            if x < 0.6 or len(pvars) >= 4:
                lit = (_choice(rng, task.unary), (_choice(rng, pvars),))
            elif x < 0.8:
                new = names[len(pvars)]
                r = _choice(rng, task.binary)
                old = _choice(rng, pvars)
                args = (old, new) if (r in task.symmetric or rng.random() < 0.5) else (new, old)
                if r in task.symmetric:
                    args = tuple(sorted(args))
                lit = (r, args)
                pvars.append(new)
            else:
                new = names[len(pvars)]
                lit = (task.part_pred, ("A", new))
                pvars.append(new)
            if lit not in lits:
                lits.append(lit)
        # every part variable must occur in at least two literals
        counts = {v: 0 for v in pvars}
        for _, args in lits:
            for a in args:
                if a in counts:
                    counts[a] += 1
        if all(c >= 2 for c in counts.values()) and len(lits) == body_size:
            return ("A", tuple(lits))


def draw_target(rng: random.Random, task: Task) -> tuple[list, int]:
    lo, hi = COVERAGE_RANGE
    while True:
        if rng.random() < 0.6:
            rules = [random_rule(rng, task, _randint(rng, 2, 4))]
        else:
            rules = [random_rule(rng, task, _randint(rng, 2, 3)) for _ in range(2)]
        covs = [rule_coverage(task, r) for r in rules]
        cov = 0
        for c in covs:
            cov |= c
        frac = bin(cov).count("1") / task.n
        if not lo <= frac <= hi:
            continue
        if len(rules) == 2:
            only0 = bin(covs[0] & ~covs[1]).count("1") / task.n
            only1 = bin(covs[1] & ~covs[0]).count("1") / task.n
            if min(only0, only1) < 0.05:
                continue
        return rules, cov


def build_task(rng: random.Random, family: str, name: str, n_trials: int) -> dict:
    """One domain (shared background facts and pool/test split) and its instances.

    Every instance has its OWN hidden target program, so labels of one
    instance say nothing about another instance's concept.
    """
    from data.ilp_core import format_rule

    domain = build_domain(rng, family, prefix="e")
    task = Task({"task": name, "family": family, **domain})
    order = _shuffle(rng, list(range(task.n)))
    pool = sorted(order[:POOL_SIZE])
    test = sorted(order[POOL_SIZE:])
    ex = task.examples

    def new_target(min_pool: int):
        while True:
            rules, cov = draw_target(rng, task)
            pos = [i for i in pool if cov >> i & 1]
            neg = [i for i in pool if not cov >> i & 1]
            tpos = sum(1 for i in test if cov >> i & 1)
            if min(len(pos), len(neg)) >= min_pool and min(tpos, len(test) - tpos) >= MIN_TEST_PER_CLASS:
                return rules, cov, pos, neg

    instances = []
    for trial in range(n_trials):
        def add(setting: str, sampler, noisy_level: int = 0, draw: str = "", min_pool: int = 1):
            rules, cov, pos, neg = new_target(min_pool)
            idx = sampler(pos, neg)
            labels = {i: bool(cov >> i & 1) for i in idx}
            if noisy_level:
                for i in _sample(rng, idx, round(noisy_level * len(idx) / 100)):
                    labels[i] = rng.random() < 0.5
            instances.append({
                "id": f"{name}/{setting}/t{trial}{draw}",
                "setting": setting,
                "trial": trial,
                "noisy": bool(noisy_level),
                "pos": [ex[i] for i in idx if labels[i]],
                "neg": [ex[i] for i in idx if not labels[i]],
                "target": [format_rule(r) for r in rules],
                "test_labels": [int(cov >> i & 1) for i in test],
            })

        for size, draws in SIZES.items():
            for d in range(draws):
                add(f"size_{size}", lambda p, n, k=size: _sample(rng, pool, k), draw=f"d{d}" if draws > 1 else "")
        for n_pos in BALANCE_POS:
            add(f"balance_20_pos{n_pos}",
                lambda p, n, k=n_pos: sorted(_sample(rng, p, k) + _sample(rng, n, 20 - k)),
                min_pool=MIN_POOL_PER_CLASS_BALANCE)
        add("standard", lambda p, n: _sample(rng, pool, STANDARD_SIZE))
        for level in NOISE_LEVELS:
            add(f"noise_{level}", lambda p, n: _sample(rng, pool, STANDARD_SIZE), noisy_level=level)

    return {
        "task": name,
        "family": family,
        **domain,
        "test_examples": [ex[i] for i in test],
        "instances": instances,
    }


def build_suite(seed: int, n_tasks_per_family: int, n_trials: int, prefix: str) -> dict:
    rng = random.Random(seed)
    tasks = []
    for k in range(n_tasks_per_family):
        for family in ("trains", "zendo"):
            tasks.append(build_task(rng, family, f"{prefix}{family}{k:02d}", n_trials))
    return {
        "format": "relational-ilp-v1",
        "description": "Trains/Zendo-style relational ILP tasks; see data/ilp_tasks.py",
        "tasks": tasks,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/train_tasks.json")
    parser.add_argument("--seed", type=int, default=20240917)
    parser.add_argument("--tasks-per-family", type=int, default=10)
    parser.add_argument("--trials", type=int, default=3)
    parser.add_argument("--prefix", default="tr_")
    args = parser.parse_args()
    suite = build_suite(args.seed, args.tasks_per_family, args.trials, args.prefix)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(suite, separators=(",", ":")) + "\n")
    n_inst = sum(len(t["instances"]) for t in suite["tasks"])
    print(f"wrote {out}: {len(suite['tasks'])} tasks, {n_inst} instances")


if __name__ == "__main__":
    main()
