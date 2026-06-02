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
- The first compute job built/started the container and generated
  `data/tasks.json`, confirming the job script reached the reproduction code.

## Results

No completed compute-job scores yet. Job `af2f5a90-b0e` failed before running
the learner because clean container imports could not resolve the `method`
package.

## Remaining

- Run the reproduction job and inspect `scoring/scores.json`.
- If results do not support the core one-class/data-efficiency claims, adjust
  the task scale or candidate budget while preserving the paper's procedure.
- Commit the working environment before submission and update milestones after
  the job result is available.

## Issues

- The paper reports few exact numeric values and no absolute accuracy tables, so
  `reference.json` uses only the numeric deltas and max-loss constraints stated
  in the text.
- Fixed the first job failure by adding package `__init__.py` files and setting
  `PYTHONPATH=/home/user` in scripts that import workspace modules.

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
