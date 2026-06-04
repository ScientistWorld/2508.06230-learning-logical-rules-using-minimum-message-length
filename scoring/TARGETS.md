# Evaluation Targets

## Constraint: balanced_general_parity

Tests whether low-label gains come without sacrificing ordinary balanced
training settings.
- **Metric:** `balanced_accuracy_delta` (higher is better; fractional units)
- **Constraint:** `max_pairwise_loss_pct` (lower is better)
- **Context:** `tpr_delta_pct` and `tnr_delta_pct` show which side of the
  held-out balance changes.
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`

## Primary: one_example_data_efficiency

Tests whether a learner can generalise from a single labelled training example.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **Paper context:** the reported size-1 improvement is `+6.8 +/- 2.4%`.
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`

## Ablation: generality_prior_ablation

Tests whether the default allowed configuration affects single-example
generalisation relative to a matched less-informative configuration.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **Paper context:** the reported size-1 improvement is `+6.6 +/- 2.6%`.
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`
