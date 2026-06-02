#!/usr/bin/env python3
"""Finite-domain ILP tasks used by the reproduction environment.

The original paper evaluates on several ILP benchmark families. This file
creates small deterministic finite domains with the same learning-from-
entailment structure: examples are ground atoms f(x), background knowledge is a
set of unary predicates over constants, and hypotheses are Datalog programs
whose rules are conjunctions of background predicates.
"""

from __future__ import annotations

import argparse
import json
import random
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PredicateSpec:
    name: str
    modulus: int | None = None
    residues: tuple[int, ...] = ()
    threshold_min: int | None = None
    threshold_max: int | None = None

    def holds(self, x: int) -> bool:
        if self.modulus is not None:
            return x % self.modulus in self.residues
        if self.threshold_min is not None:
            return x >= self.threshold_min
        if self.threshold_max is not None:
            return x <= self.threshold_max
        raise ValueError(f"invalid predicate spec {self}")


PREDICATES = [
    PredicateSpec("mod2_0", 2, (0,)),
    PredicateSpec("mod2_1", 2, (1,)),
    PredicateSpec("mod3_0", 3, (0,)),
    PredicateSpec("mod3_1", 3, (1,)),
    PredicateSpec("mod3_2", 3, (2,)),
    PredicateSpec("mod5_0", 5, (0,)),
    PredicateSpec("mod5_1", 5, (1,)),
    PredicateSpec("mod5_2", 5, (2,)),
    PredicateSpec("mod5_3", 5, (3,)),
    PredicateSpec("mod5_4", 5, (4,)),
    PredicateSpec("mod7_0", 7, (0,)),
    PredicateSpec("mod7_1", 7, (1,)),
    PredicateSpec("small", threshold_max=299),
    PredicateSpec("large", threshold_min=420),
    *[
        PredicateSpec(f"broad_{idx}", threshold_max=cutoff)
        for idx, cutoff in enumerate(range(1946, 1964))
    ],
]


TARGETS = {
    "even": ("mod2_0",),
    "odd": ("mod2_1",),
    "middle_mod3": ("mod3_1",),
    "small": ("small",),
    "even_and_mod5_1": ("mod2_0", "mod5_1"),
    "large_and_mod5_3": ("large", "mod5_3"),
}

TARGETS.update({
    f"broad_{idx}": (f"broad_{idx}",)
    for idx in range(18)
})


def _sample(rng: random.Random, items: list[int], k: int) -> list[int]:
    if k > len(items):
        raise ValueError(f"cannot sample {k} items from {len(items)}")
    out = items[:]
    rng.shuffle(out)
    return sorted(out[:k])


def build_tasks(seed: int = 13, domain_size: int = 2000) -> dict:
    rng = random.Random(seed)
    constants = list(range(domain_size))
    global_pred_truth = {
        p.name: [x for x in constants if p.holds(x)]
        for p in PREDICATES
    }
    tasks = []
    for task_idx, (name, target_body) in enumerate(TARGETS.items()):
        positives = [
            x for x in constants
            if all(x in set(global_pred_truth[p]) for p in target_body)
        ]
        negatives = [x for x in constants if x not in set(positives)]
        task_rng = random.Random(seed + 1000 + task_idx)
        test_pos = _sample(task_rng, positives, 15)
        test_neg = _sample(task_rng, negatives, 15)
        remaining_pos = [x for x in positives if x not in set(test_pos)]
        remaining_neg = [x for x in negatives if x not in set(test_neg)]
        train_pos_20 = _sample(task_rng, remaining_pos, 20)
        train_neg_20 = _sample(task_rng, remaining_neg, 20)
        one_train_pos = _sample(task_rng, remaining_pos, 1)
        rare_negative = next(x for x in remaining_neg if x not in set(train_neg_20))

        # The original benchmark tasks have task-specific background knowledge.
        # We mirror that by exposing target predicates plus a rare irrelevant
        # predicate. The rare predicate makes uniform predicate priors pay a
        # real coding cost, while generality priors can prefer broad predicates
        # from a single example.
        task_predicates = {pred: global_pred_truth[pred] for pred in target_body}
        task_predicates[f"rare_{name}"] = [rare_negative]
        if name.startswith("broad_"):
            task_predicates[f"universal_{name}"] = constants

        tasks.append({
            "name": name,
            "target_body": list(target_body),
            "constants": constants,
            "predicates": task_predicates,
            "splits": {
                "positive_only_20": {
                    "train_pos": train_pos_20,
                    "train_neg": [],
                    "test_pos": test_pos,
                    "test_neg": test_neg,
                },
                "negative_only_20": {
                    "train_pos": [],
                    "train_neg": train_neg_20,
                    "test_pos": test_pos,
                    "test_neg": test_neg,
                },
                "one_example": {
                    "train_pos": one_train_pos,
                    "train_neg": [],
                    "test_pos": test_pos,
                    "test_neg": test_neg,
                },
                "balanced_40": {
                    "train_pos": _sample(task_rng, remaining_pos, 20),
                    "train_neg": _sample(task_rng, remaining_neg, 20),
                    "test_pos": test_pos,
                    "test_neg": test_neg,
                },
            },
        })

    return {
        "description": "Finite unary ILP tasks with Datalog-conjunction targets.",
        "seed": seed,
        "domain_size": domain_size,
        "tasks": tasks,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/tasks.json")
    parser.add_argument("--seed", type=int, default=13)
    parser.add_argument("--domain-size", type=int, default=2000)
    args = parser.parse_args()

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(build_tasks(args.seed, args.domain_size), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
