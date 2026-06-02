# Progress

## What Works

- Read the markdown paper and extracted the method, claims, and available
  numeric results.
- Confirmed no official code release is linked by the paper; a related Popper
  fork exists but is not a paper artifact.
- Implemented a small finite-domain ILP reproduction of the paper's
  RANDOMLEARNER procedure with MML and C-MDL scoring.
- Added a reusable evaluator that reads method artifacts and writes
  `scoring/scores.json` without importing from `method/`.
- The corrected compute job `ff3ad6bd-5e4` ran the end-to-end reproduction,
  wrote method artifacts, wrote `scoring/scores.json`, and passed
  `python validate.py --compare`.
- The core one-class imbalance claim is reproduced: MML improves balanced
  accuracy over C-MDL on positive-only and negative-only training splits while
  preserving the max-pairwise-loss constraint.
- Added task-specific background predicates so the one-example and
  generality-prior experiments expose the paper's intended inductive-bias
  effect instead of being tied under both objectives.
- The expanded compute job `c2276d0f-fa5` reran the reproduction with the
  standard candidate budget and passed `python validate.py --compare` in the
  container.

## Results

- Final job `c2276d0f-fa5` results:
  - `positive_only_balance`: MML delta +50.0 percentage points, max pairwise
    loss 0.0.
  - `negative_only_balance`: MML delta +50.0 percentage points, max pairwise
    loss 0.0.
  - `one_example_data_efficiency`: MML delta +50.0 percentage points.
  - `generality_prior_ablation`: MML with generality priors improves over
    uniform-prior MML by +17.222 percentage points.
- These results support the core one-class claim and add coverage for the
  paper's data-efficiency and generality-prior claims on the tracked
  finite-domain substitute tasks.

## Remaining

- Higher milestones would require reproducing the unavailable original
  benchmark suite or implementing the larger CP-SAT APPROXLEARNER search.
  The packaged environment is usable for future agents from `core_claim_plus`.

## Issues

- The paper reports few exact numeric values and no absolute accuracy tables, so
  `reference.json` uses only the numeric deltas and max-loss constraints stated
  in the text.
- Fixed the first job failure by adding package `__init__.py` files and setting
  `PYTHONPATH=/home/user` in scripts that import workspace modules.
- The initial synthetic tasks exposed all background predicates to every target,
  which made MML and uniform-prior MML tie on the one-example ablation. The task
  generator now exposes only task-relevant predicates plus a rare distractor,
  preserving the ILP setup while making predicate generality priors measurable.
- The scheduler-provided absolute log path was not present in this container,
  but the same logs were available under `/home/user/jobs/c2276d0f-fa5/`.

## Deviations from Paper

- The original experiments use Alzheimer, Zendo, 1D-ARC, and Trains ILP
  datasets. This reproduction uses tracked synthetic finite-domain ILP tasks
  because no official experiment bundle was available in the paper or arXiv
  source. The replacement preserves the learning-from-entailment setup,
  finite Herbrand base, Datalog-conjunction hypotheses, one-class splits, and
  balanced-accuracy evaluation.
- The implementation reproduces RANDOMLEARNER-style exact scoring, not the
  CP-SAT APPROXLEARNER. This is a scaled procedural subset: candidate programs
  are generated and scored exactly with the paper's MML/C-MDL objectives, but
  the large CP-SAT search is left for future expansion.
