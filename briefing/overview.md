# Overview

- **Paper ID:** 2508.06230
- **Title:** Learning Logical Rules Using Minimum Message Length
- **Domain:** Inductive Logic Programming / Probabilistic Logic
- **TL;DR:** A Bayesian MML message-length objective for choosing logic
  programs, compared with the C-MDL (size + errors) objective of MaxSynth.

## Short Summary

The paper derives a two-part MML cost for probabilistic wrappers around
deterministic Datalog programs and scores random candidate programs with it
(RandomLearner). Against C-MDL it reports parity on standard and noisy tasks
and gains with few or class-imbalanced examples.

## Key Results (paper)

- Size-1 training sets: MML +6.8 +/- 2.4 pp balanced accuracy over C-MDL;
  generality priors +6.6 +/- 2.6 pp over uniform priors.
- Size 20, varying positive proportion: MML ahead in 11/12 conditions
  (Figure 1).
- Standard and 10-50% noise tasks: no significant difference.

## This gym

60 hidden Trains/Zendo-style relational tasks (synthetic, generated like the
paper's Trains and Zendo benchmarks) replace the paper's 30 datasets; the
reference learner is the paper's RandomLearner with the paper's settings.
