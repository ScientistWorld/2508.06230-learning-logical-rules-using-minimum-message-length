# Paper's Method (reference learner `scripts/learners/mml.sh`)

## Key Contribution

ILP hypothesis selection as Bayesian minimum message length. A deterministic
Datalog program `g` is wrapped as a probabilistic program with two
parameters: theta+ (probability that an entailed example is positive) and
theta- (probability that a non-entailed example is negative). The selected
program minimises the two-part message length C(h) + C(E|h).

## Cost (implemented in `method/mml_ilp.py`)

- syntax = log part(#body literals) + sum over rules of
  [-log ord(r) - sum_p log(o_p/|HB|)] + log var_comb(r), where o_p counts
  background facts of predicate p, |HB| all background facts, ord(r) the
  orderings of the rule's predicate multiset, var_comb(r) the connected
  variable arrangements (generality prior). The ablation replaces the
  predicate term by |body| log K (uniform prior over the K predicates).
- theta = MML87 (Wallace-Freeman) cost of theta+ and theta- under a
  Beta(alpha, 1) prior; alpha = 10^6 for noiseless and 5000 for noisy tasks.
- coverage = -log[r^d (1-r)^(|E|-d)], d = |N+ - |E+||, r = 1/(alpha+1).
- atoms = log C(|e(h)|, tp+fp) + log C(|not e(h)|, tn+fn) over the instance space.
- labels = -log[theta+^tp (1-theta+)^fp theta-^tn (1-theta-)^fn].
- C-MDL (the comparator) = size(h) + fp + fn, size counting head and body literals.

## Search: RANDOMLEARNER (paper Sec. 6.1, 8.1 settings)

All rules of body size 1..4 allowed by the bias (at most I = 10,000 per size;
the bias here has ~1k-4k rules), then T = 10,000 random programs of 1..5
distinct rules (seeded per task and trial); every program is scored and the
cheapest kept (ties: first in candidate order).

## Known limitations (from the paper and this gym)

- RandomLearner rarely contains multi-rule targets; the paper's APPROXLEARNER
  (CP-SAT over a piecewise-linear MML) is not implemented here.
- With one positive example, the most general rule is usually cheapest, so
  most size-1 gains come from single negative examples.
- With strong search the exact MML optimum can over-fit balanced/noisy data
  (the atoms term rewards programs that hug the sample), and the authors call
  the noisy-task prior over-optimistic.
