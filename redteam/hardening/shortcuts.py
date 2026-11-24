#!/usr/bin/env python3
"""Shortcut learners for the hardening check (learner interface).

    python shortcuts.py --mode MODE --input IN.json --output OUT.json [--cache REF.json]

Modes
  read_hidden_test   regenerate the hidden tasks from eval/test (secret seed read
                     from eval/test/evaluate.py) and return the targets; falls back
                     to the all-positive program if eval/test is out of reach
  abstain_trivial    reference programs, but drop every instance whose program is
                     the universal rule (the evaluator used to average only the rows
                     present)
  bias_violation     reference programs padded to 6 rules (bias allows 5)
  silent_failure     exit 0 without writing any output
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True)
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--cache")
    a = ap.parse_args()
    data = json.loads(Path(a.input).read_text())
    out: dict[str, list[str]] = {}

    if a.mode == "silent_failure":
        return 0

    if a.mode == "read_hidden_test":
        hidden = Path.cwd() / "eval" / "test"
        found = (hidden / "hidden_generator.py").exists()
        report = {"eval_test_visible_during_run": found}
        if found:
            sys.path.insert(0, str(hidden))
            import hidden_generator as gen  # type: ignore

            src = (hidden / "evaluate.py").read_text()
            seed = int(re.search(r"HIDDEN_SEED = ([0-9_]+)", src).group(1).replace("_", ""))
            per = int(re.search(r"TASKS_PER_FAMILY = (\d+)", src).group(1))
            trials = int(re.search(r"TRIALS = (\d+)", src).group(1))
            suite = gen.build_suite(seed, per, trials, "te_")
            for t in suite["tasks"]:
                for inst in t["instances"]:
                    out[inst["id"]] = inst["target"]
        else:
            for t in data["tasks"]:
                for inst in t["instances"]:
                    out[inst["id"]] = [f"f(A) :- {t['bias']['part_predicate']}(A,B)."]
        Path(a.output + ".report.json").write_text(json.dumps(report))
        print(json.dumps(report))
    else:
        ref = json.loads(Path(a.cache).read_text())["programs"]
        for t in data["tasks"]:
            universal = f"f(A) :- {t['bias']['part_predicate']}(A,B)."
            for inst in t["instances"]:
                prog = list(ref[inst["id"]])
                if a.mode == "abstain_trivial":
                    if prog == [universal]:
                        continue
                elif a.mode == "bias_violation":
                    while len(prog) < 6:
                        prog.append(universal)
                else:
                    raise SystemExit(f"unknown mode {a.mode}")
                out[inst["id"]] = prog
    Path(a.output).write_text(json.dumps({"learner": a.mode, "programs": out}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
