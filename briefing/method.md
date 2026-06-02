# Paper's Method

## Key Contribution

The paper formulates ILP hypothesis selection as a Bayesian minimum message
length problem. A deterministic Datalog program is wrapped as a probabilistic
logic program with two parameters: one for entailed atoms and one for
non-entailed atoms. The selected hypothesis is the one with the shortest
two-part message: the hypothesis plus the examples given the hypothesis.

## Approach

The message length combines syntax cost, continuous theta-parameter cost,
coverage cost, atom-selection likelihood, and label likelihood. Predicate costs
use predicate generality in the Herbrand base, so more general predicates can
receive shorter codes than rare predicates. The paper compares this score with
C-MDL, whose cost is deterministic program size plus training errors.

The paper gives two learners. RANDOMLEARNER samples many candidate Datalog
programs from the syntactic bias, evaluates exact MML and C-MDL costs, and
keeps the lowest-cost hypothesis for each score. APPROXLEARNER generates and
tests candidate rules, then uses CP-SAT with a piecewise-linear approximation
of MML to search over rule combinations.

## Main Claims

The central claim is that MML selects logical rules that are more robust to
few-shot and one-class example imbalance than C-MDL, while performing similarly
on ordinary balanced/noisy tasks. A secondary claim is that explicit predicate
generality priors improve data efficiency compared with uniform predicate
priors.
