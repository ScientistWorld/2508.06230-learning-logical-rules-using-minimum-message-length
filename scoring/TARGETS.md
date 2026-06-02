# Evaluation Targets

## Primary: positive_only_balance

Tests whether a learner can infer useful rules when all observed training
examples are positive.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **Constraint:** `max_pairwise_loss_pct` (lower is better)
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`

## Primary: negative_only_balance

Tests whether a learner can infer useful rules when all observed training
examples are negative.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **Constraint:** `max_pairwise_loss_pct` (lower is better)
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`

## Constraint: balanced_general_parity

Tests whether the one-class gains come without sacrificing ordinary balanced
training settings.
- **Metric:** `max_pairwise_loss_pct` (lower is better)
- **Benefit context:** `balanced_accuracy_delta_pct`, `tpr_delta_pct`, and
  `tnr_delta_pct` should remain close to the reference result rather than
  showing a large regression.
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`

## Primary: one_example_data_efficiency

Tests whether a learner can generalise from a single labelled training example.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **Paper context:** the reported size-1 improvement is `+6.8 +/- 2.4%`.
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`

## Ablation: generality_prior_ablation

Tests whether a configured inductive-bias component affects single-example
generalisation.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **Paper context:** the reported size-1 improvement is `+6.6 +/- 2.6%`.
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`
