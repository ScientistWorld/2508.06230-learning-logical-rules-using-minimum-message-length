# Research Direction

## Research Problem

This benchmark studies symbolic rule learning from relational background
knowledge when labels are sparse, noisy, or imbalanced. The research question is
how to choose compact logical hypotheses that generalise from limited examples
without collapsing to trivial all-positive or all-negative explanations.

## Core Contribution

The paper's contribution is a message-length based objective for selecting
logical hypotheses, including probabilistic treatment of entailed and
non-entailed examples and priors over rule syntax. Scientists should work on
this family of symbolic hypothesis-selection methods.

## Approach Scope

In-bounds changes include better candidate generation, more accurate
message-length approximations, improved priors, alternative constraint solving,
and extensions that still learn and score logical rules over the same finite
relational task representation.

## Out of Bounds

Out-of-bounds changes include replacing logical-rule learning with a neural or
feature-vector classifier, using test labels during training, changing the
default splits to make the task easier, or improving scores only by adding more
training labels. Such changes sidestep the paper's claim about symbolic ILP
hypothesis selection under sparse and imbalanced labels.
