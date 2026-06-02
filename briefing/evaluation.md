# Evaluation

## Metrics

The primary metric is balanced test accuracy, averaged over tasks. Reported
scores use pairwise percentage-point differences relative to the designated
reference result on the same task and split. Higher balanced-accuracy delta is
better.

For one-class settings, `max_pairwise_loss_pct` is a constraint metric: it is
the worst task-level loss of a candidate relative to the reference result.
Lower is better because improvement should not come from sacrificing individual
tasks.

## Evaluation Targets

The reusable gym scores five low-label logical-rule learning settings:

- `positive_only_balance`: all observed training examples are positive.
- `negative_only_balance`: all observed training examples are negative.
- `balanced_general_parity`: ordinary balanced labels are available.
- `one_example_data_efficiency`: only one labelled example is available.
- `generality_prior_ablation`: the default candidate is compared with a
  deliberately less informative configuration.

The paper-reported reference values for these settings are recorded in
`scoring/reference.json`.

## Evaluation Protocol

The reusable evaluator reads a method artifact containing per-task predictions
or scored task rows, recomputes per-task balanced test accuracy against the
fixed held-out labels, and writes `scoring/scores.json`. It does not import
from `method/`. The reproduction uses fixed finite-domain logical-rule tasks
with held-out positive and negative examples so future methods are evaluated on
the same examples.
