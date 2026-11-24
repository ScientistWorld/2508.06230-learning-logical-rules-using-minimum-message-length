# Copy of data/ilp_core.py owned by the hidden test (eval/test never imports data/).
#!/usr/bin/env python3
"""Problem utilities for the relational ILP tasks (no learning logic here).

A *task* is a finite relational domain: a set of examples (the instance
space), each made of parts, with background facts

    <part_predicate>(Example, Part)      e.g. has_car(e12, e12_0)
    <unary>(Part)                        e.g. short(e12_0)
    <binary>(Part, Part)                 e.g. infront(e12_0, e12_1)

and a learning *instance* is a training set of labelled examples drawn from the
task.  A hypothesis is a Datalog program defining ``f/1``:

    f(A) :- has_car(A,B), short(B), infront(B,C), long(C).

This module provides what any learner needs to work with that format:

* :class:`Task` -- indexes a task's facts.
* :func:`parse_program` / :func:`check_program` -- the program language and
  the syntactic bias (max body literals, variables, rules, connectedness).
* :func:`rule_coverage` / :func:`program_coverage` -- which examples a rule or
  program entails, as an int bitset over ``task.examples``.
* :func:`enumerate_rules` -- every canonical rule allowed by the bias up to a
  body size.
* :func:`random_programs` -- the generic random-program generator used by the
  shipped learners (random sets of enumerated rules).

Everything uses only the standard library.
"""

from __future__ import annotations

import itertools
import json
import random
import re
import zlib
from pathlib import Path

HEAD = "f"
RULE_RE = re.compile(r"^\s*f\(\s*([A-Z][A-Za-z0-9_]*)\s*\)\s*:-\s*(.+?)\s*\.\s*$")
LIT_RE = re.compile(r"\s*([a-z][a-z0-9_]*)\(\s*([^()]*?)\s*\)\s*(?:,|$)")
VAR_RE = re.compile(r"^[A-Z][A-Za-z0-9_]*$")


# ---------------------------------------------------------------------------
# Task indexing
# ---------------------------------------------------------------------------


class Task:
    """Index of one task's instance space and background facts."""

    def __init__(self, data: dict):
        self.name: str = data["task"]
        self.family: str = data.get("family", "")
        self.bias: dict = data["bias"]
        self.examples: list[str] = list(data["examples"])
        self.ex_index = {e: i for i, e in enumerate(self.examples)}
        self.n = len(self.examples)
        self.all_mask = (1 << self.n) - 1
        self.part_pred: str = self.bias["part_predicate"]
        self.unary: list[str] = list(self.bias["unary"])
        self.binary: list[str] = list(self.bias["binary"])
        self.symmetric: set[str] = set(self.bias.get("symmetric", []))
        self.max_body: int = int(self.bias["max_body_literals"])
        self.max_vars: int = int(self.bias["max_vars"])
        self.max_rules: int = int(self.bias["max_rules"])
        facts = data["facts"]
        self.facts = facts
        self.parts_of: list[list[str]] = [[] for _ in range(self.n)]
        self.owner: dict[str, int] = {}
        for ex, part in facts[self.part_pred]:
            i = self.ex_index[ex]
            self.parts_of[i].append(part)
            self.owner[part] = i
        self.unary_sets: dict[str, set[str]] = {p: set(facts.get(p, [])) for p in self.unary}
        self.fwd: dict[str, dict[str, set[str]]] = {}
        self.bwd: dict[str, dict[str, set[str]]] = {}
        for r in self.binary:
            f: dict[str, set[str]] = {}
            b: dict[str, set[str]] = {}
            for x, y in facts.get(r, []):
                f.setdefault(x, set()).add(y)
                b.setdefault(y, set()).add(x)
            self.fwd[r] = f
            self.bwd[r] = b
        # Predicate occurrence counts in the background knowledge.
        self.pred_counts: dict[str, int] = {self.part_pred: len(facts[self.part_pred])}
        for p in self.unary:
            self.pred_counts[p] = len(facts.get(p, []))
        for r in self.binary:
            self.pred_counts[r] = len(facts.get(r, []))
        self.n_facts = sum(self.pred_counts.values())
        self.arity = {self.part_pred: 2, **{p: 1 for p in self.unary}, **{r: 2 for r in self.binary}}
        self._cov_cache: dict[tuple, int] = {}

    def mask(self, example_ids) -> int:
        m = 0
        for e in example_ids:
            m |= 1 << self.ex_index[e]
        return m

    def ids(self, mask: int) -> list[str]:
        return [self.examples[i] for i in range(self.n) if mask >> i & 1]


def load_tasks(path: str | Path) -> tuple[dict, list[Task]]:
    data = json.loads(Path(path).read_text())
    return data, [Task(t) for t in data["tasks"]]


# ---------------------------------------------------------------------------
# Program language
# ---------------------------------------------------------------------------

Literal = tuple  # (pred, (arg, ...))
Rule = tuple  # (head_var, (literal, ...))


def parse_rule(text: str) -> Rule:
    m = RULE_RE.match(text)
    if m is None:
        raise ValueError(f"cannot parse rule {text!r}")
    head_var, body = m.group(1), m.group(2)
    lits = []
    pos = 0
    while pos < len(body):
        lm = LIT_RE.match(body, pos)
        if lm is None or lm.end() == pos:
            raise ValueError(f"cannot parse body of {text!r} at {body[pos:]!r}")
        args = tuple(a.strip() for a in lm.group(2).split(",")) if lm.group(2).strip() else ()
        for a in args:
            if not VAR_RE.match(a):
                raise ValueError(f"argument {a!r} in {text!r} is not a variable")
        lits.append((lm.group(1), args))
        pos = lm.end()
    if not lits:
        raise ValueError(f"empty body in {text!r}")
    return head_var, tuple(lits)


def parse_program(lines: list[str]) -> list[Rule]:
    return [parse_rule(line) for line in lines if line.strip()]


def format_rule(rule: Rule) -> str:
    head, lits = rule
    body = ", ".join(f"{p}({','.join(a)})" for p, a in lits)
    return f"f({head}) :- {body}."


def check_rule(task: Task, rule: Rule) -> None:
    """Raise ValueError if ``rule`` violates the task's syntactic bias."""
    head, lits = rule
    if len(lits) > task.max_body:
        raise ValueError(f"rule has {len(lits)} body literals > {task.max_body}")
    variables = {head}
    adj: dict[str, set[str]] = {head: set()}
    for p, args in lits:
        if p not in task.arity:
            raise ValueError(f"unknown predicate {p!r}")
        if len(args) != task.arity[p]:
            raise ValueError(f"{p} expects {task.arity[p]} arguments")
        for a in args:
            variables.add(a)
            adj.setdefault(a, set())
        for a in args:
            adj[a].update(args)
    if len(variables) > task.max_vars:
        raise ValueError(f"rule uses {len(variables)} variables > {task.max_vars}")
    seen = {head}
    stack = [head]
    while stack:
        v = stack.pop()
        for w in adj[v]:
            if w not in seen:
                seen.add(w)
                stack.append(w)
    if seen != variables:
        raise ValueError("rule body is not connected to the head variable")


def check_program(task: Task, rules: list[Rule]) -> None:
    if len(rules) > task.max_rules:
        raise ValueError(f"program has {len(rules)} rules > {task.max_rules}")
    for r in rules:
        check_rule(task, r)


# ---------------------------------------------------------------------------
# Evaluation (least-model semantics of a non-recursive Datalog rule)
# ---------------------------------------------------------------------------


def _plan(task: Task, rule: Rule) -> list[tuple]:
    """Order literals so each one has a bound variable when it is reached."""
    head, lits = rule
    bound = {head}
    remaining = list(lits)
    plan = []
    while remaining:
        pick = None
        for lit in remaining:  # prefer pure checks
            if all(a in bound for a in lit[1]):
                pick = lit
                break
        if pick is None:
            for lit in remaining:
                if any(a in bound for a in lit[1]):
                    pick = lit
                    break
        if pick is None:
            raise ValueError("disconnected rule")
        remaining.remove(pick)
        plan.append(pick)
        bound.update(pick[1])
    return plan


def _holds(task: Task, plan: list[tuple], k: int, env: dict) -> bool:
    if k == len(plan):
        return True
    p, args = plan[k]
    if p == task.part_pred:
        x, y = args
        xv, yv = env.get(x), env.get(y)
        if xv is not None and yv is not None:
            return isinstance(xv, int) and task.owner.get(yv) == xv and _holds(task, plan, k + 1, env)
        if xv is not None:
            if not isinstance(xv, int):
                return False
            for part in task.parts_of[xv]:
                env[y] = part
                if _holds(task, plan, k + 1, env):
                    del env[y]
                    return True
            env.pop(y, None)
            return False
        if isinstance(yv, int) or yv not in task.owner:
            return False
        env[x] = task.owner[yv]
        ok = _holds(task, plan, k + 1, env)
        del env[x]
        return ok
    if len(args) == 1:
        v = env[args[0]]
        return isinstance(v, str) and v in task.unary_sets[p] and _holds(task, plan, k + 1, env)
    x, y = args
    xv, yv = env.get(x), env.get(y)
    if xv is not None and yv is not None:
        return isinstance(xv, str) and yv in task.fwd[p].get(xv, ()) and _holds(task, plan, k + 1, env)
    if xv is not None:
        if not isinstance(xv, str):
            return False
        cands, var = task.fwd[p].get(xv, ()), y
    else:
        if not isinstance(yv, str):
            return False
        cands, var = task.bwd[p].get(yv, ()), x
    for c in cands:
        env[var] = c
        if _holds(task, plan, k + 1, env):
            del env[var]
            return True
    env.pop(var, None)
    return False


def rule_coverage(task: Task, rule: Rule) -> int:
    """Bitset (over ``task.examples``) of the examples the rule entails."""
    key = (rule[0], tuple(sorted(rule[1])))
    hit = task._cov_cache.get(key)
    if hit is not None:
        return hit
    plan = _plan(task, rule)
    head = rule[0]
    mask = 0
    for i in range(task.n):
        if _holds(task, plan, 0, {head: i}):
            mask |= 1 << i
    task._cov_cache[key] = mask
    return mask


def program_coverage(task: Task, rules: list[Rule]) -> int:
    mask = 0
    for r in rules:
        mask |= rule_coverage(task, r)
    return mask


# ---------------------------------------------------------------------------
# Bias enumeration
# ---------------------------------------------------------------------------

_PART_VARS = "BCDEFGHIJ"


def _canonical(task: Task, lits: frozenset) -> tuple:
    pvars = sorted({a for _, args in lits for a in args if a != "A"})
    best = None
    for perm in itertools.permutations(_PART_VARS[: len(pvars)]):
        ren = dict(zip(pvars, perm))
        ren["A"] = "A"
        out = []
        for p, args in lits:
            new = tuple(ren[a] for a in args)
            if p in task.symmetric:
                new = tuple(sorted(new))
            out.append((p, new))
        cand = tuple(sorted(out))
        if best is None or cand < best:
            best = cand
    return best


def enumerate_rules(task: Task, max_body: int | None = None) -> dict[int, list[Rule]]:
    """All canonical connected rules, grouped by body size (1..max_body).

    Literals are type-correct: ``part_predicate(A, V)`` introduces a new part
    variable, unary predicates apply to part variables and binary relations
    link a part variable to an existing or new part variable.
    """
    max_body = max_body or task.max_body
    level = {_canonical(task, frozenset({(task.part_pred, ("A", "B"))}))}
    out: dict[int, list[Rule]] = {1: [("A", lits) for lits in sorted(level)]}
    for size in range(2, max_body + 1):
        nxt = set()
        for lits in level:
            pvars = sorted({a for _, args in lits for a in args if a != "A"})
            n_vars = 1 + len(pvars)
            new_var = _PART_VARS[len(pvars)]
            have = set(lits)
            options = []
            if n_vars < task.max_vars:
                options.append((task.part_pred, ("A", new_var)))
            for v in pvars:
                for p in task.unary:
                    options.append((p, (v,)))
                for r in task.binary:
                    for w in pvars:
                        if w != v:
                            options.append((r, (v, w)))
                    if n_vars < task.max_vars:
                        options.append((r, (v, new_var)))
                        if r not in task.symmetric:
                            options.append((r, (new_var, v)))
            for lit in options:
                p, args = lit
                if p in task.symmetric:
                    lit = (p, tuple(sorted(args)))
                if lit in have:
                    continue
                nxt.add(_canonical(task, frozenset(have | {lit})))
        level = nxt
        out[size] = [("A", lits) for lits in sorted(level)]
    return out


# ---------------------------------------------------------------------------
# Random programs (the generic generate-and-score search)
# ---------------------------------------------------------------------------


def stable_seed(*parts) -> int:
    return zlib.crc32("|".join(str(p) for p in parts).encode())


def random_programs(
    rules: list[Rule],
    rng: random.Random,
    n_programs: int,
    max_clauses: int,
) -> list[tuple[int, ...]]:
    """``n_programs`` random programs, each a sorted tuple of rule indices.

    A program draws ``c`` uniformly from 1..max_clauses and then ``c`` distinct
    rules uniformly from ``rules``.  Only ``rng.random()`` is used so the
    stream is identical across Python versions.
    """
    n = len(rules)
    out = []
    for _ in range(n_programs):
        c = 1 + int(rng.random() * min(max_clauses, n))
        chosen: set[int] = set()
        while len(chosen) < c:
            chosen.add(int(rng.random() * n))
        out.append(tuple(sorted(chosen)))
    return out


def rule_pool(task: Task, rng: random.Random, max_per_size: int, max_body: int | None = None) -> list[Rule]:
    """Rules of every body size 1..max_body, at most ``max_per_size`` per size."""
    pool: list[Rule] = []
    for size, rules in sorted(enumerate_rules(task, max_body).items()):
        if len(rules) > max_per_size:
            idx = list(range(len(rules)))
            for i in range(len(idx) - 1, 0, -1):  # Fisher-Yates with rng.random()
                j = int(rng.random() * (i + 1))
                idx[i], idx[j] = idx[j], idx[i]
            rules = [rules[i] for i in sorted(idx[:max_per_size])]
        pool.extend(rules)
    return pool
