# Overview

- **Paper ID:** 2508.06230
- **Title:** Learning Logical Rules Using Minimum Message Length
- **Domain:** Inductive Logic Programming / Probabilistic Logic
- **TL;DR:** The paper replaces an MDL-style ILP objective with a Bayesian MML
  message-length objective that better handles sparse and one-class examples.

## Short Summary

The paper studies learning logical rules from examples and background
knowledge, especially when examples are noisy, sparse, or imbalanced. It derives
a two-part MML cost for probabilistic wrappers around deterministic Datalog
programs and compares this cost to C-MDL. The reported experiments show similar
performance on standard balanced/noisy tasks, but better performance when only
few examples or one class of examples are available.

## Key Results

- On exclusively positive examples, MML improves over C-MDL by 9.2 percentage
  points in balanced accuracy.
- On exclusively negative examples, MML improves over C-MDL by 25.9 percentage
  points.
- With one training example, MML improves over C-MDL by 6.8 percentage points,
  and generality priors improve over uniform predicate priors by 6.6 points.
