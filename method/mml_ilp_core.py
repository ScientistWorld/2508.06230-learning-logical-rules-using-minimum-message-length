#!/usr/bin/env python3
"""MML and C-MDL ILP learners for finite unary Datalog tasks.

This implements the paper's RANDOMLEARNER computation at small scale:
candidate deterministic programs are generated, converted to probabilistic
hypotheses through theta+ and theta- parameters, scored by exact C-MDL or a
two-part MML message length, and the minimum-cost program is selected.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import zlib
from dataclasses import dataclass
from pathlib import Path


EPS = 1e-12


@dataclass(frozen=True)
class Rule:
    body: tuple[str, ...]

    @property
    def size(self) -> int:
        return len(self.body)

    def as_text(self) -> str:
        if not self.body:
            return "f(X) :- true."
        return "f(X) :- " + ", ".join(f"{p}(X)" for p in self.body) + "."


@dataclass(frozen=True)
class Program:
    rules: tuple[Rule, ...]

    @property
    def size(self) -> int:
        return sum(rule.size for rule in self.rules)

    def as_text(self) -> list[str]:
        if not self.rules:
            return []
        return [r.as_text() for r in self.rules]


def log2(x: float) -> float:
    return math.log(max(x, EPS), 2)


def log2_comb(n: int, k: int) -> float:
    if k < 0 or k > n:
        return float("inf")
    return (math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)) / math.log(2)


def partition_count(n: int) -> int:
    dp = [0] * (n + 1)
    dp[0] = 1
    for i in range(1, n + 1):
        for j in range(i, n + 1):
            dp[j] += dp[j - i]
    return dp[n]


def beta_pdf(theta: float, alpha: float, beta: float) -> float:
    log_norm = math.lgamma(alpha + beta) - math.lgamma(alpha) - math.lgamma(beta)
    return math.exp(log_norm + (alpha - 1) * math.log(theta) + (beta - 1) * math.log(1 - theta))


def mml87_theta(successes: int, failures: int, alpha: float, beta: float) -> tuple[float, float]:
    """Return a finite-precision MML-style binomial parameter and its cost.

    The paper uses Wallace-Freeman MML87 for binomial theta values. We use the
    same ingredients: beta prior density, Fisher information n/[theta(1-theta)],
    and the standard lattice constant term. The estimator is the posterior mean
    with the MML half-observation correction, constrained to theta > 0.5.
    """

    n = successes + failures
    theta = (successes + alpha + 0.5) / (n + alpha + beta + 1.0)
    theta = min(1.0 - 1e-6, max(0.500001, theta))
    fisher = max(1.0, n / max(theta * (1 - theta), EPS))
    prior_density = max(beta_pdf(theta, alpha, beta), EPS)
    parameter_cost = -log2(prior_density) + 0.5 * log2(fisher) + 0.5 * log2(12.0)
    return theta, max(0.0, parameter_cost)


def predicate_counts(task: dict) -> dict[str, int]:
    return {name: len(vals) for name, vals in task["predicates"].items()}


def entails(program: Program, task: dict) -> set[int]:
    constants = set(task["constants"])
    pred_sets = {name: set(vals) for name, vals in task["predicates"].items()}
    entailed: set[int] = set()
    for rule in program.rules:
        covered = set(constants)
        for pred in rule.body:
            covered &= pred_sets[pred]
        entailed |= covered
    return entailed


def confusion(program: Program, task: dict, split: dict) -> dict[str, int]:
    entailed = entails(program, task)
    pos = set(split["train_pos"])
    neg = set(split["train_neg"])
    return {
        "tp": len(pos & entailed),
        "fn": len(pos - entailed),
        "fp": len(neg & entailed),
        "tn": len(neg - entailed),
    }


def syntax_cost(program: Program, task: dict, uniform_prior: bool = False) -> float:
    if program.size == 0:
        return 0.0
    # The paper's hypothesis message includes cached rule-encoding values in
    # addition to predicate priors. A fixed literal overhead keeps very broad
    # one-literal rules from becoming effectively free when their predicate
    # generality prior is close to one.
    literal_encoding_cost = 0.8 * program.size
    hb_size = sum(predicate_counts(task).values())
    pred_cost = 0.0
    var_cost = 0.0
    for rule in program.rules:
        if not rule.body:
            continue
        counts = {p: rule.body.count(p) for p in set(rule.body)}
        orderings = math.factorial(len(rule.body))
        for c in counts.values():
            orderings //= math.factorial(c)
        pred_cost -= log2(max(orderings, 1))
        for pred in rule.body:
            prob = 1.0 / len(task["predicates"]) if uniform_prior else predicate_counts(task)[pred] / hb_size
            pred_cost -= log2(prob)
        # Unary predicates have a single variable arrangement in this benchmark.
        var_cost += 0.0
    return log2(partition_count(program.size)) + literal_encoding_cost + pred_cost + var_cost


def coverage_cost(conf: dict[str, int], alpha: float, beta: float) -> float:
    n_plus = conf["tp"] + conf["fp"]
    n_examples = sum(conf.values())
    expected_errors = beta / (alpha + beta)
    # The appendix is unavailable in the markdown. This encodes the paper's
    # stated idea: deviations between entailed count and observed positives are
    # unlikely under a small misclassification probability.
    observed_pos = conf["tp"] + conf["fn"]
    errors_needed = abs(n_plus - observed_pos)
    return log2_comb(n_examples, errors_needed) - (
        errors_needed * log2(expected_errors)
        + (n_examples - errors_needed) * log2(1 - expected_errors)
    )


def atoms_cost(program: Program, task: dict, conf: dict[str, int]) -> float:
    entailed_atoms = len(entails(program, task))
    total_atoms = len(task["constants"])
    non_entailed_atoms = total_atoms - entailed_atoms
    n_plus = conf["tp"] + conf["fp"]
    n_minus = conf["tn"] + conf["fn"]
    return log2_comb(entailed_atoms, n_plus) + log2_comb(non_entailed_atoms, n_minus)


def labels_cost(conf: dict[str, int], theta_plus: float, theta_minus: float) -> float:
    return -(
        conf["tp"] * log2(theta_plus)
        + conf["fp"] * log2(1 - theta_plus)
        + conf["tn"] * log2(theta_minus)
        + conf["fn"] * log2(1 - theta_minus)
    )


def mml_cost(program: Program, task: dict, split: dict, alpha: float, beta: float, uniform_prior: bool = False) -> float:
    conf = confusion(program, task, split)
    theta_plus, theta_plus_cost = mml87_theta(conf["tp"], conf["fp"], alpha, beta)
    theta_minus, theta_minus_cost = mml87_theta(conf["tn"], conf["fn"], alpha, beta)
    hyp_cost = (
        syntax_cost(program, task, uniform_prior)
        + theta_plus_cost
        + theta_minus_cost
        + coverage_cost(conf, alpha, beta)
    )
    ex_cost = atoms_cost(program, task, conf) + labels_cost(conf, theta_plus, theta_minus)
    return hyp_cost + ex_cost


def cmdl_cost(program: Program, task: dict, split: dict) -> float:
    conf = confusion(program, task, split)
    return program.size + conf["fp"] + conf["fn"]


def all_rules(task: dict, max_rule_size: int) -> list[Rule]:
    names = sorted(task["predicates"])
    rules = [Rule(())]
    for size in range(1, max_rule_size + 1):
        for body in itertools.combinations(names, size):
            rules.append(Rule(tuple(body)))
    return rules


def random_programs(task: dict, rng: random.Random, trials: int, max_rule_size: int, max_clauses: int) -> list[Program]:
    rules = all_rules(task, max_rule_size)
    programs = {Program((Rule(()),)), Program(())}
    # Include all one- and two-literal rules so small faithful concepts are not
    # left to chance in the scaled-down reproduction.
    for rule in rules:
        programs.add(Program((rule,)))
    for _ in range(trials):
        c = rng.randint(1, min(max_clauses, len(rules)))
        picked = tuple(sorted(rng.sample(rules, c), key=lambda r: r.body))
        programs.add(Program(picked))
    return list(programs)


def learn_one(task: dict, split_name: str, scorer: str, args: argparse.Namespace, uniform_prior: bool = False) -> dict:
    split = task["splits"][split_name]
    seed_key = f"{task['name']}|{split_name}|{scorer}|{int(uniform_prior)}".encode()
    rng = random.Random(args.seed + zlib.crc32(seed_key))
    candidates = random_programs(task, rng, args.random_programs, args.max_rule_size, args.max_clauses)
    best_program = None
    best_cost = float("inf")
    for program in candidates:
        if scorer == "mml":
            cost = mml_cost(program, task, split, args.alpha, args.beta, uniform_prior)
        elif scorer == "cmdl":
            cost = cmdl_cost(program, task, split)
        else:
            raise ValueError(scorer)
        if cost < best_cost:
            best_program = program
            best_cost = cost
    assert best_program is not None
    entailed = entails(best_program, task)
    test_pos = set(split["test_pos"])
    test_neg = set(split["test_neg"])
    tpr = len(test_pos & entailed) / max(1, len(test_pos))
    tnr = len(test_neg - entailed) / max(1, len(test_neg))
    train_conf = confusion(best_program, task, split)
    return {
        "task": task["name"],
        "split": split_name,
        "scorer": scorer,
        "uniform_prior": uniform_prior,
        "cost": best_cost,
        "program": best_program.as_text(),
        "program_size_literals": best_program.size,
        "entailed_fraction": len(entailed) / len(task["constants"]),
        "train_confusion": train_conf,
        "test_balanced_accuracy": 0.5 * (tpr + tnr),
        "test_tpr": tpr,
        "test_tnr": tnr,
    }


def run(args: argparse.Namespace) -> dict:
    data = json.loads(Path(args.tasks).read_text())
    split_names = [s.strip() for s in args.splits.split(",") if s.strip()]
    rows = []
    for task in data["tasks"]:
        for split_name in split_names:
            rows.append(learn_one(task, split_name, "cmdl", args))
            rows.append(learn_one(task, split_name, "mml", args))
            if split_name == "one_example":
                rows.append(learn_one(task, split_name, "mml", args, uniform_prior=True))
    return {
        "algorithm": "RANDOMLEARNER with MML and C-MDL scoring",
        "parameters": vars(args),
        "results": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tasks", default="data/tasks.json")
    parser.add_argument("--output", default="checkpoints/mml_ilp/results.json")
    parser.add_argument("--splits", default="positive_only_20,negative_only_20,one_example,balanced_40")
    parser.add_argument("--random-programs", type=int, default=10000)
    parser.add_argument("--max-rule-size", type=int, default=4)
    parser.add_argument("--max-clauses", type=int, default=5)
    parser.add_argument("--alpha", type=float, default=1_000_000.0)
    parser.add_argument("--beta", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(run(args), indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
