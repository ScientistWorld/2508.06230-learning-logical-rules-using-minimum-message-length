# Evaluation

## Metrics

The primary metric is balanced test accuracy, averaged over tasks. Reported
scores use pairwise percentage-point differences relative to a reference
learner on the same task and split. Higher balanced-accuracy delta is better.

For one-class settings, `max_pairwise_loss_pct` is a constraint metric: it is
the worst task-level loss of the proposed learner relative to the reference
learner. Lower is better because the paper claims improvement without large
losses on individual tasks.

## Baselines and Targets

The paper compares against C-MDL, a minimum-description-length ILP cost equal
to program size plus false positives plus false negatives. The reported numeric
targets available from the paper are:

- Exclusively positive examples: MML improves over C-MDL by 9.2 +/- 2.7
  percentage points, with maximum loss 4.8 percentage points.
- Exclusively negative examples: MML improves over C-MDL by 25.9 +/- 4.0
  percentage points, with maximum loss 0.0 percentage points.
- One training example: MML improves over C-MDL by 6.8 +/- 2.4 percentage
  points.
- One training example with predicate generality priors: standard MML improves
  over MML with uniform predicate priors by 6.6 +/- 2.6 percentage points.

## Evaluation Protocol

The reusable evaluator reads a method artifact containing per-task predictions
or scored task rows, computes per-task balanced test accuracy, and writes
`scoring/scores.json`. It does not import from `method/`. The reproduction uses
fixed finite-domain ILP tasks with held-out positive and negative examples so
future methods are evaluated on the same examples.
