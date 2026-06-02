# Experiment Overview

## positive_only_balance

This experiment tests whether the system remains useful when training data
contains only positive examples. It is designed to catch degenerate learners
that explain the observed labels by predicting every possible test atom as
positive.

## negative_only_balance

This experiment tests whether the system remains useful when training data
contains only negative examples. It checks whether a learner can avoid a
degenerate rule set while still identifying positive held-out atoms.

## balanced_general_parity

This experiment checks the no-sacrifice side of the claim. It uses the same
tasks with ordinary balanced training labels and measures whether the method
stays comparable to the reference result instead of trading one-class gains for
standard-setting regressions.

## one_example_data_efficiency

This experiment tests the data-efficiency claim under an extreme low-label
setting. Each task supplies only one labelled training atom, and success is
measured on a balanced held-out set.

## generality_prior_ablation

This experiment checks whether an important inductive-bias component matters in
the low-label setting. It compares the default configuration against a
deliberately less informative configuration.
