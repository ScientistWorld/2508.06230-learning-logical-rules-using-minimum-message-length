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

## Primary: one_example_data_efficiency

Tests whether a learner can generalise from a single labelled training example.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`

## Ablation: generality_prior_ablation

Tests whether predicate-prior choices affect single-example generalisation.
- **Metric:** `balanced_accuracy_delta_pct` (higher is better)
- **How to run:** `bash scripts/method.sh`, then `bash scripts/evaluate.sh`
