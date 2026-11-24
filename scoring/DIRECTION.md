# Research Direction

## Research Problem

Choosing a logic program that generalises from sparse, one-sided or noisy
labelled examples over relational background knowledge.

## Core Contribution of the paper

A Bayesian message-length objective (MML) for selecting Datalog programs,
with priors favouring general predicates and a likelihood that penalises
over-general programs, scored over random candidate programs.

## Where there is room

- Search: the reference scores 10,000 random programs; multi-rule targets are
  rarely among them. Better search for low message length (cf. the paper's
  CP-SAT APPROXLEARNER) is open.
- Priors: the paper calls its noisy-task prior over-optimistic and suggests
  better (learned) priors; the size-1 regime is far from solved.
- Balanced data: a stronger search under the exact MML objective can over-fit;
  objectives or model selection that keep the one-class advantages without
  that cost are in scope.

## Out of Bounds

Non-symbolic classifiers, using held-out labels, hard-coding the synthetic
generator's choices, or exceeding the hypothesis bias.
