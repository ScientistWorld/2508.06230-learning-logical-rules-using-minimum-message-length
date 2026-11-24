#!/usr/bin/env python3
"""Analysis for variant_paper_candidate_space: how much do exact cost ties decide?

For every hidden-test task row, take all programs tied at the minimum cost and
compute the expected test balanced accuracy if the tie were broken uniformly at
random (instead of by program text). Reports the expected MML - C-MDL and
MML - MML-uniform deltas on the hidden-test tasks. Analysis only; reads labels.
"""

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from eval.program_eval import entailed_atoms  # noqa: E402

TEST_TASKS = {"odd", "small", *[f"broad_{i}" for i in range(11, 18)]}

rows = json.loads(Path(sys.argv[1]).read_text())["results"]
tasks = {t["name"]: t for t in json.loads(Path(sys.argv[2]).read_text())["tasks"]}


def ba(program, task, split):
    ent = entailed_atoms(program, task)
    s = task["splits"][split]
    pos, neg = set(s["test_pos"]), set(s["test_neg"])
    return 0.5 * (len(pos & ent) / len(pos) + len(neg - ent) / len(neg))


expected = {}
for r in rows:
    if r["task"] not in TEST_TASKS:
        continue
    arm = "mml_uniform" if r.get("uniform_prior") else r["scorer"]
    tied = r.get("tied_programs") or [r["program"]]
    vals = [ba(p, tasks[r["task"]], r["split"]) for p in tied]
    expected[(r["task"], r["split"], arm)] = {
        "chosen_ba": r["test_balanced_accuracy"],
        "n_tied": r.get("n_tied_at_min", 1),
        "tied_programs": tied,
        "expected_ba_random_tiebreak": statistics.mean(vals),
    }


def delta(split, a, b, key):
    ds = [100 * (expected[(t, split, a)][key] - expected[(t, split, b)][key]) for t in sorted(TEST_TASKS)]
    return statistics.mean(ds)


out = {
    "per_row": {"|".join(k): v for k, v in sorted(expected.items())},
    "one_example_mml_minus_cmdl_pct": {
        "text_tiebreak": delta("one_example", "mml", "cmdl", "chosen_ba"),
        "random_tiebreak_expected": delta("one_example", "mml", "cmdl", "expected_ba_random_tiebreak"),
    },
    "ablation_mml_minus_uniform_pct": {
        "text_tiebreak": delta("one_example", "mml", "mml_uniform", "chosen_ba"),
        "random_tiebreak_expected": delta("one_example", "mml", "mml_uniform", "expected_ba_random_tiebreak"),
    },
    "parity_mml_minus_cmdl_pct": {
        "text_tiebreak": delta("balanced_40", "mml", "cmdl", "chosen_ba"),
        "random_tiebreak_expected": delta("balanced_40", "mml", "cmdl", "expected_ba_random_tiebreak"),
    },
}
Path(sys.argv[3]).write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps({k: v for k, v in out.items() if k != "per_row"}, indent=2))
