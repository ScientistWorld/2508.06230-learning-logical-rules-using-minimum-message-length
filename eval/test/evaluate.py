#!/usr/bin/env python3
"""Hidden-test evaluator for the relational ILP gym.

Run with no arguments (``bash scripts/evaluate_test.sh``).  It

1. builds the hidden test tasks in memory (``hidden_generator.py``, secret
   seed) -- the target programs and test labels never touch the disk;
2. writes a learner input (background facts, bias and training examples
   only) to a private temporary directory;
3. moves ``eval/test`` out of the workspace, runs every learner
   ``scripts/learners/<name>.sh INPUT OUTPUT`` found on disk, and restores
   ``eval/test`` afterwards;
4. parses each returned program, checks it against the task's syntactic bias,
   computes which examples it entails with its own Datalog evaluator and
   scores held-out balanced accuracy against the in-memory labels;
5. scores the gym's fixed comparators (``fixed_baselines.json``: C-MDL and
   uniform-prior MML programs for the same instances);
6. writes ``scoring/scores_test.json`` (any old file is deleted first).

A learner that crashes, times out, omits an instance or returns a program the
bias does not allow is a failed run: every one of its instances counts as
balanced accuracy 0, so every metric takes its worst value.  The proposed
slot ``mml`` is always reported, as failed if no such learner exists.  If the
evaluator itself fails, it still writes worst values for every learner.

Maintainer modes (used once to build the fixed comparators):
    evaluate.py --write-learner-input PATH
    evaluate.py --store-fixed-baselines NAME=PROGRAMS.json [...]
"""

from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import hidden_core as core  # noqa: E402  (local copy; never the agent's data/)
import hidden_generator as gen  # noqa: E402

SLICE = "test"
HIDDEN_SEED = 7_310_488_215_903
TASKS_PER_FAMILY = 30
TRIALS = 5
TASK_PREFIX = "te_"
OUTPUT = ROOT / "scoring" / "scores_test.json"
FIXED = HERE / "fixed_baselines.json"
LEARNER_DIR = ROOT / "scripts" / "learners"
PROPOSED = "mml"
FIXED_NAMES = ("c_mdl", "mml_uniform_priors")
LEARNER_TIMEOUT_S = 4 * 3600  # generous hang guard; the reference needs minutes
NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
WORST_K = 5  # tasks averaged by the worst-task loss constraint

SETTINGS = {
    "size_1": "data_efficiency",
    "size_5": "data_efficiency",
    "size_10": "data_efficiency",
    "size_20": "data_efficiency",
    "size_50": "data_efficiency",
    "balance_20_pos20": "example_balance",
    "balance_20_pos16": "example_balance",
    "balance_20_pos12": "example_balance",
    "balance_20_pos8": "example_balance",
    "balance_20_pos4": "example_balance",
    "balance_20_pos0": "example_balance",
    "standard": "standard_parity",
    "noise_10": "noise_robustness",
    "noise_20": "noise_robustness",
    "noise_30": "noise_robustness",
}


# ---------------------------------------------------------------------------
# Hidden suite
# ---------------------------------------------------------------------------


def build_suite() -> dict:
    return gen.build_suite(HIDDEN_SEED, TASKS_PER_FAMILY, TRIALS, TASK_PREFIX)


def learner_input(suite: dict) -> dict:
    keep = ("task", "family", "bias", "examples", "facts")
    tasks = []
    for t in suite["tasks"]:
        d = {k: t[k] for k in keep}
        d["instances"] = [
            {k: inst[k] for k in ("id", "setting", "trial", "noisy", "pos", "neg")}
            for inst in t["instances"]
        ]
        tasks.append(d)
    return {"format": "relational-ilp-v1", "split": SLICE, "tasks": tasks}


class Truth:
    """In-memory labels and indexes for scoring (one hidden target per instance)."""

    def __init__(self, suite: dict):
        self.tasks: dict[str, core.Task] = {}
        self.test_pos: dict[str, int] = {}
        self.test_neg: dict[str, int] = {}
        self.instances: list[tuple[str, str, str]] = []  # (task, instance id, setting)
        for t in suite["tasks"]:
            task = core.Task(t)
            self.tasks[t["task"]] = task
            for inst in t["instances"]:
                labels = inst["test_labels"]
                self.test_pos[inst["id"]] = task.mask([e for e, y in zip(t["test_examples"], labels) if y])
                self.test_neg[inst["id"]] = task.mask([e for e, y in zip(t["test_examples"], labels) if not y])
                self.instances.append((t["task"], inst["id"], inst["setting"]))

    def balanced_accuracy(self, task_name: str, inst_id: str, program: list[str]) -> float:
        task = self.tasks[task_name]
        rules = core.parse_program(program)
        core.check_program(task, rules)
        cov = core.program_coverage(task, rules)
        pos, neg = self.test_pos[inst_id], self.test_neg[inst_id]
        tpr = (cov & pos).bit_count() / pos.bit_count()
        tnr = (neg & ~cov).bit_count() / neg.bit_count()
        return 0.5 * (tpr + tnr)


def score_programs(truth: Truth, programs) -> tuple[dict[str, float] | None, str | None]:
    """Per-instance balanced accuracy, or (None, reason) if the output is invalid."""
    if not isinstance(programs, dict):
        return None, "output has no 'programs' mapping"
    out: dict[str, float] = {}
    for task_name, inst_id, _ in truth.instances:
        prog = programs.get(inst_id)
        if not isinstance(prog, list) or not all(isinstance(r, str) for r in prog):
            return None, f"missing or malformed program for {inst_id}"
        try:
            out[inst_id] = truth.balanced_accuracy(task_name, inst_id, prog)
        except Exception as exc:  # parse error or bias violation
            return None, f"invalid program for {inst_id}: {exc}"
    return out, None


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------


def _mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def method_metrics(truth: Truth, ba: dict[str, float], cmdl: dict[str, float], unif: dict[str, float]) -> dict:
    by_setting: dict[str, list[tuple[str, float, float, float]]] = {}
    for task_name, inst_id, setting in truth.instances:
        by_setting.setdefault(setting, []).append((task_name, ba[inst_id], cmdl[inst_id], unif[inst_id]))

    def gain(settings: list[str], ref_idx: int = 2) -> float:
        rows = [r for s in settings for r in by_setting[s]]
        return 100.0 * _mean([r[1] - r[ref_idx] for r in rows])

    def worst_task_loss(settings: list[str], k: int = WORST_K) -> float:
        """Mean of the k largest per-task losses (trial-averaged) against C-MDL."""
        per_task: dict[str, list[float]] = {}
        for s in settings:
            for task_name, b, c, _ in by_setting[s]:
                per_task.setdefault(task_name, []).append(b - c)
        losses = sorted((max(0.0, -100.0 * _mean(v)) for v in per_task.values()), reverse=True)
        return _mean(losses[:k])

    balance = [s for s, e in SETTINGS.items() if e == "example_balance"]
    noise = [s for s, e in SETTINGS.items() if e == "noise_robustness"]
    return {
        "data_efficiency": {
            "size1_ba_gain_over_cmdl_pp": gain(["size_1"]),
            "size1_ba_gain_over_uniform_prior_pp": gain(["size_1"], ref_idx=3),
            "sizes_5_to_50_ba_gain_over_cmdl_pp": gain(["size_5", "size_10", "size_20", "size_50"]),
        },
        "example_balance": {
            "ba_gain_over_cmdl_pp": gain(balance),
            "positive_only_ba_gain_over_cmdl_pp": gain(["balance_20_pos20"]),
            "negative_only_ba_gain_over_cmdl_pp": gain(["balance_20_pos0"]),
        },
        "standard_parity": {
            "ba_gain_over_cmdl": gain(["standard"]) / 100.0,  # BA fraction
            "worst5_task_loss_vs_cmdl_pp": worst_task_loss(["standard"]),
        },
        "noise_robustness": {
            "ba_gain_over_cmdl": gain(noise) / 100.0,  # BA fraction
            "worst5_task_loss_vs_cmdl_pp": worst_task_loss(noise),
        },
    }


def mean_ba_by_experiment(truth: Truth, ba: dict[str, float]) -> dict[str, float]:
    acc: dict[str, list[float]] = {}
    for _, inst_id, setting in truth.instances:
        acc.setdefault(SETTINGS[setting], []).append(ba[inst_id])
    return {k: round(100.0 * _mean(v), 3) for k, v in acc.items()}


# ---------------------------------------------------------------------------
# Running learners with eval/test hidden
# ---------------------------------------------------------------------------


def discover_learners() -> tuple[list[str], list[str]]:
    names, skipped = [], []
    if LEARNER_DIR.is_dir():
        for path in sorted(LEARNER_DIR.glob("*.sh")):
            name = path.stem
            if not NAME_RE.match(name) or name in FIXED_NAMES:
                skipped.append(name)
                continue
            names.append(name)
    return names, skipped


class HiddenEvalDir:
    """Move eval/test out of the workspace while agent code runs."""

    def __init__(self) -> None:
        self.stash = Path(tempfile.mkdtemp(prefix="evt_"))
        self.moved = self.stash / "t"

    def __enter__(self):
        shutil.move(str(HERE), str(self.moved))
        return self

    def __exit__(self, *exc):
        if self.moved.exists() and not HERE.exists():
            shutil.move(str(self.moved), str(HERE))
        shutil.rmtree(self.stash, ignore_errors=True)
        return False


def run_learners(names: list[str], input_path: Path, work: Path) -> dict[str, dict]:
    results: dict[str, dict] = {}
    with HiddenEvalDir():
        for name in names:
            out = work / f"{name}.programs.json"
            log = work / f"{name}.log"
            start = time.time()
            rc: int | str
            try:
                with open(log, "w") as fh:
                    rc = subprocess.run(
                        ["bash", str(LEARNER_DIR / f"{name}.sh"), str(input_path), str(out)],
                        cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT,
                        timeout=LEARNER_TIMEOUT_S,
                    ).returncode
            except subprocess.TimeoutExpired:
                rc = "timeout"
            except Exception as exc:  # pragma: no cover
                rc = f"error: {exc}"
            programs = None
            if rc == 0 and out.exists():
                try:
                    programs = json.loads(out.read_text()).get("programs")
                except Exception:
                    programs = None
            tail = log.read_text()[-2000:] if log.exists() else ""
            results[name] = {"rc": rc, "programs": programs, "seconds": round(time.time() - start, 1), "log_tail": tail}
    return results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def failed_ba(truth: Truth) -> dict[str, float]:
    return {inst_id: 0.0 for _, inst_id, _ in truth.instances}


def write_scores(payload: dict) -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    tmp = OUTPUT.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, indent=2) + "\n")
    os.replace(tmp, OUTPUT)


def worst_case_payload(names: list[str], reason: str) -> dict:
    """Used only if the evaluator itself breaks: worst values for every learner."""
    worst = {
        "data_efficiency": {"size1_ba_gain_over_cmdl_pp": -100.0, "size1_ba_gain_over_uniform_prior_pp": -100.0,
                            "sizes_5_to_50_ba_gain_over_cmdl_pp": -100.0},
        "example_balance": {"ba_gain_over_cmdl_pp": -100.0, "positive_only_ba_gain_over_cmdl_pp": -100.0,
                            "negative_only_ba_gain_over_cmdl_pp": -100.0},
        "standard_parity": {"ba_gain_over_cmdl": -1.0, "worst5_task_loss_vs_cmdl_pp": 100.0},
        "noise_robustness": {"ba_gain_over_cmdl": -1.0, "worst5_task_loss_vs_cmdl_pp": 100.0},
    }
    experiments = {exp: {"results": {n: dict(m) for n in sorted(set(names) | {PROPOSED})}} for exp, m in worst.items()}
    return {"_metadata": {"slice": SLICE, "evaluator_error": reason}, "experiments": experiments}


def evaluate() -> dict:
    suite = build_suite()
    truth = Truth(suite)
    fixed = json.loads(FIXED.read_text())
    fixed_ba: dict[str, dict[str, float]] = {}
    for name in FIXED_NAMES:
        ba, why = score_programs(truth, fixed.get(name))
        if ba is None:
            raise RuntimeError(f"fixed comparator {name} is invalid: {why}")
        fixed_ba[name] = ba

    names, skipped = discover_learners()
    work = Path(tempfile.mkdtemp(prefix="evt_run_"))
    try:
        input_path = work / "learner_input.json"
        input_path.write_text(json.dumps(learner_input(suite), separators=(",", ":")))
        del suite  # targets and labels stay only inside `truth`
        runs = run_learners(names, input_path, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    per_method: dict[str, dict[str, float]] = dict(fixed_ba)
    status: dict[str, dict] = {}
    for name in sorted(set(names) | {PROPOSED}):
        run = runs.get(name)
        if run is None:
            per_method[name] = failed_ba(truth)
            status[name] = {"failed": True, "reason": "no learner scripts/learners/%s.sh" % name}
            continue
        ba, why = (None, f"learner exit status {run['rc']}") if run["rc"] != 0 else score_programs(truth, run["programs"])
        failed = ba is None
        per_method[name] = failed_ba(truth) if failed else ba
        status[name] = {"failed": failed, "reason": why, "seconds": run["seconds"]}
        if failed:
            status[name]["log_tail"] = run["log_tail"]

    experiments: dict[str, dict] = {}
    for name, ba in per_method.items():
        metrics = method_metrics(truth, ba, fixed_ba["c_mdl"], fixed_ba["mml_uniform_priors"])
        for exp, vals in metrics.items():
            experiments.setdefault(exp, {"results": {}})["results"][name] = vals
    return {
        "_metadata": {
            "slice": SLICE,
            "tasks": len(truth.tasks),
            "instances": len(truth.instances),
            "learners": names,
            "skipped_learner_files": skipped,
            "fixed_comparators": list(FIXED_NAMES),
            "status": status,
            "mean_test_ba_pct": {n: mean_ba_by_experiment(truth, ba) for n, ba in per_method.items()},
            # Per-instance held-out BA (instance generation order) for paired comparisons.
            "per_instance_ba": {
                n: ",".join(f"{ba[i]:.4f}" for _, i, _ in truth.instances) for n, ba in per_method.items()
            },
            "per_instance_settings": ",".join(s for _, _, s in truth.instances),
        },
        "experiments": experiments,
    }


def main(argv: list[str]) -> int:
    if argv[:1] == ["--write-learner-input"]:
        Path(argv[1]).write_text(json.dumps(learner_input(build_suite()), separators=(",", ":")))
        print(f"wrote {argv[1]}")
        return 0
    if argv[:1] == ["--store-fixed-baselines"]:
        truth = Truth(build_suite())
        payload = {"_note": "Fixed comparator programs for the hidden test instances (built by scripts/build_fixed_baselines.sh)."}
        for spec in argv[1:]:
            name, path = spec.split("=", 1)
            progs = json.loads(Path(path).read_text())["programs"]
            ba, why = score_programs(truth, progs)
            if ba is None:
                raise SystemExit(f"{name}: {why}")
            payload[name] = {i: progs[i] for _, i, _ in truth.instances}
        FIXED.write_text(json.dumps(payload, separators=(",", ":")) + "\n")
        print(f"wrote {FIXED}")
        return 0
    if argv:
        print("evaluate.py takes no arguments", file=sys.stderr)

    def _terminate(signum, frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, _terminate)
    if OUTPUT.exists():
        OUTPUT.unlink()
    try:
        payload = evaluate()
    except BaseException as exc:  # still write worst values, then fail
        names, _ = discover_learners()
        write_scores(worst_case_payload(names, f"{type(exc).__name__}: {exc}"))
        print(f"evaluator error: {exc}", file=sys.stderr)
        return 1
    write_scores(payload)
    for name, st in payload["_metadata"]["status"].items():
        print(f"[test] {name}: {'FAILED - ' + str(st['reason']) if st['failed'] else 'ok'}")
    print(f"wrote {OUTPUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
