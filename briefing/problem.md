# Problem Definition

## Research Question

Learn a logical rule set (a Datalog program defining `f/1`) from relational
background knowledge and a handful of labelled examples, so that the program
classifies *unseen* examples of the same domain correctly. The labelled
examples may be very few (a single example), drawn from only one class
(all positive or all negative), or noisy (some labels randomised). The
question is how to choose, among the many programs consistent with (or close
to) the training labels, the one that generalises.

## Why It Matters

Symbolic rule learners (inductive logic programming) are used where data are
scarce, structured and need an interpretable answer: game rules, drug
activity, abstract reasoning puzzles. In such settings training sets are tiny
and often one-sided. Choosing the most compact program that fits the labels
fails there: with only positives, "everything is positive" fits perfectly;
with only negatives, "nothing is positive" does. A good learner must still
recover a useful concept.

## The Task Format

Each task is a finite domain of 400 structured examples (trains made of
cars, or scenes made of pieces). Every part has categorical attributes
(unary predicates such as `short/1`, `red/1`) and parts are linked by a
relation (`infront/2` or the symmetric `contact/2`); `has_car/2` /
`has_piece/2` link an example to its parts. A learning *instance* gives the
domain's facts plus a training set of examples labelled by that instance's own
hidden target program, and asks for a program; it is scored on 200 held-out
examples of the same domain whose labels the learner never sees (their facts
are part of the domain). Instances of the same domain share background facts
but each has a different target, so labels do not carry over between them.

Programs use the language

    f(A) :- has_car(A,B), short(B), infront(B,C), long(C).

with variables only (no constants), at most 4 body literals and 6 variables
per rule, at most 5 rules, and every body variable connected to the head.

## Success Criteria

Success is held-out balanced accuracy (mean of true-positive and true-negative
rate) across many hidden tasks, in four regimes: very small training sets,
class-imbalanced and one-class training sets, ordinary training sets of 100
examples, and ordinary training sets with label noise. Gains in the low-label
regimes must not come from losing accuracy in the ordinary and noisy regimes.
