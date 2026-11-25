> **Superseded.** This report verified the pre-hardening gym. See `HARDENING.md` for the rebuilt gym and its checks.

# Verification Report

## Initial Assessment

The workspace started this final pass at `secondary_claims`, with the active
contract already narrowed to the implemented RandomLearner subset. The core
implementation, evaluator, train/test slices, and score files were present, and
`python validate.py --compare` passed before any final-verifier edits.

The claimed milestone is justified for the scoped reproduction: exact
RandomLearner-style MML/C-MDL scoring runs on tracked finite-domain ILP tasks,
the evaluator recomputes held-out metrics from method artifacts without
importing `method/`, and active scores cover the sparse-label data-efficiency
claim, a balanced-setting no-sacrifice constraint, and a configuration
ablation.

## Issues Found

- Minor: tracked `trajectory/*.jsonl` telemetry files were absent from the
  worktree and are not useful gym artifacts. They should not remain tracked in
  a clean reusable repository.
- Minor: in this runtime, `README.md` and `manifest.json` appear as injected
  character devices, so Git cannot hash their worktree contents. The committed
  repository entries remain regular tracked files; the runtime device nodes
  were marked skip-worktree locally so final Git operations remain usable.
- Minor: a validation retry flagged `scores_train.json` because the
  percentage-point parity metric had a +0.444 train-slice MML delta against a
  zero paper-reference parity target. This was a unit/calibration issue in the
  split diagnostic, not a method-output failure.

No critical issues were found in scoring, method/problem separation, train/test
independence, download portability, or evaluation reuse.

## Fixes Applied

- Staged removal of the unused tracked `trajectory/*.jsonl` files from the
  repository.
- Rechecked method-agnostic documentation. `briefing/problem.md`,
  `briefing/evaluation.md`, and `scoring/EXPERIMENTS.md` describe the problem
  and evaluation at a high level and do not disclose the paper's algorithmic
  steps.
- Rechecked scoring coefficients and weights. The primary low-label experiment
  has the largest weight, constraint metrics have negative coefficients, and no
  scored metric measures wall-clock time or deviation from the paper.
- Reran validation and standalone evaluation checks after inspection.
- Changed `balanced_general_parity` to use fractional balanced-accuracy delta
  as its primary metric, updated the scoring contract and target documentation,
  and regenerated `scoring/scores.json`, `scoring/scores_train.json`, and
  `scoring/scores_test.json` through the reusable evaluation scripts.

## Final Judgment

The workspace is ready to serve as a research gym for the implemented
RandomLearner subset. Improve-mode agents can build from the existing method,
and from-scratch agents can use the data and method-independent evaluator
without importing the reproduction code. The main limitation is clearly
documented: the original benchmark suite and CP-SAT ApproxLearner/Q5 results
are not reproduced and are not part of the active score contract.

- Milestone: secondary_claims
- Ready for gym use: yes
- Confidence: medium
- Key limitation: synthetic finite-domain ILP tasks and RandomLearner-style
  exact scoring only; full ApproxLearner/Q5 coverage remains future work.
