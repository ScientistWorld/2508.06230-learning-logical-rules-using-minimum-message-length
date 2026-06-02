# Experiment Overview

## balanced_general_parity

This experiment checks the no-sacrifice side of the benchmark. It uses tasks
where ordinary balanced training labels are available and measures whether a
submission stays comparable to the designated reference result instead of
improving low-label settings by regressing in standard settings.

## one_example_data_efficiency

This experiment tests the data-efficiency claim under an extreme low-label
setting. Each task supplies only one labelled training atom, and success is
measured on a balanced held-out set.

## generality_prior_ablation

This experiment checks whether the default allowed configuration matters in the
low-label setting. It compares the submitted default result against a matched
less-informative configuration that uses the same data and candidate space.
