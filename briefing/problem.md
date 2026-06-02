# Problem Definition

## Research Question

The task is to learn logical rules from finite relational background knowledge
and labelled ground examples when the labels may be sparse, noisy, or strongly
imbalanced. A successful learner should return a compact hypothesis that
generalises beyond the observed examples instead of merely fitting the labelled
training atoms.

## Why It Matters

Many scientific and symbolic-learning problems have few labelled relational
examples, and sometimes only examples from one class. A useful ILP learner must
still infer rules that make accurate predictions on unseen atoms.

## Success Criteria

Success is measured by balanced test accuracy on held-out positive and negative
examples. The most important settings are one-class training sets and very small
training sets, where a method must avoid degenerate all-positive or all-negative
rules while keeping good predictive accuracy.
