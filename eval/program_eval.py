#!/usr/bin/env python3
"""Method-independent evaluation of learned unary ILP programs."""

from __future__ import annotations

import re


RULE_RE = re.compile(r"^f\(X\)\s*:-\s*(.*?)\.$")
ATOM_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\(X\)$")


def parse_program(lines: list[str]) -> list[tuple[str, ...]]:
    rules: list[tuple[str, ...]] = []
    for line in lines:
        text = line.strip()
        if not text:
            continue
        match = RULE_RE.match(text)
        if match is None:
            raise ValueError(f"cannot parse learned rule: {line!r}")
        body_text = match.group(1).strip()
        if body_text == "true":
            rules.append(())
            continue
        predicates = []
        for atom in body_text.split(","):
            atom_match = ATOM_RE.match(atom.strip())
            if atom_match is None:
                raise ValueError(f"cannot parse rule literal {atom!r} in {line!r}")
            predicates.append(atom_match.group(1))
        rules.append(tuple(predicates))
    return rules


def entailed_atoms(program_lines: list[str], task: dict) -> set[int]:
    constants = set(task["constants"])
    predicate_sets = {name: set(values) for name, values in task["predicates"].items()}
    entailed: set[int] = set()
    for rule in parse_program(program_lines):
        covered = set(constants)
        for predicate in rule:
            if predicate not in predicate_sets:
                raise ValueError(f"learned rule references unknown predicate {predicate!r}")
            covered &= predicate_sets[predicate]
        entailed |= covered
    return entailed


def score_row_program(row: dict, task: dict) -> dict:
    split = task["splits"][row["split"]]
    entailed = entailed_atoms(row.get("program", []), task)
    test_pos = set(split["test_pos"])
    test_neg = set(split["test_neg"])
    tpr = len(test_pos & entailed) / max(1, len(test_pos))
    tnr = len(test_neg - entailed) / max(1, len(test_neg))
    out = dict(row)
    out["test_tpr"] = tpr
    out["test_tnr"] = tnr
    out["test_balanced_accuracy"] = 0.5 * (tpr + tnr)
    return out


def attach_recomputed_metrics(rows: list[dict], tasks_data: dict) -> list[dict]:
    tasks = {task["name"]: task for task in tasks_data["tasks"]}
    scored = []
    for row in rows:
        task = tasks.get(row["task"])
        if task is None:
            raise ValueError(f"result row references unknown task {row['task']!r}")
        scored.append(score_row_program(row, task))
    return scored
