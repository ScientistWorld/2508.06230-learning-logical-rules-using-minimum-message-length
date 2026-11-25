# Evaluation

## What you submit

A *learner*: an executable script `scripts/learners/<name>.sh` called as

    bash scripts/learners/<name>.sh INPUT_JSON OUTPUT_JSON

`INPUT_JSON` holds `{"tasks": [...]}`; each task has `task`, `family`, `bias`
(predicate names, `part_predicate`, `unary`, `binary`, `symmetric`,
`max_body_literals`, `max_vars`, `max_rules`), `examples` (the instance
space), `facts` (`{predicate: [args...]}`) and `instances`, each with `id`,
`setting`, `trial`, `noisy` (whether labels may be randomised), `pos` and `neg`
(training example ids). `OUTPUT_JSON` must be
`{"programs": {instance_id: ["f(A) :- ... .", ...]}}` with one program (a
possibly empty list of rules) for every instance. `data/ilp_core.py` parses,
checks and evaluates programs in exactly the evaluator's semantics.

The learner named `mml` is the ranked slot; every other learner on disk is
scored and reported under its own name. The names `c_mdl` and
`mml_uniform_priors` are reserved for the gym's fixed comparators and are not
run.

## How it is scored

`bash scripts/evaluate_train.sh` (visible tasks, `data/train_tasks.json`) and
the hidden test (`scripts/evaluate_test.sh`, 60 unseen tasks of the same
kind, 5 trials each, ~5,700 instances) run every learner, re-parse each
program, check it against the bias, compute which held-out examples it
entails and score balanced accuracy (BA) per instance.

Each metric is a mean paired BA difference, in percentage points, against a
**fixed comparator** shipped with the evaluator (programs a reference C-MDL
learner, and a second fixed reference learner, returned for the very same
instances). Because the comparator is fixed, every gain is your absolute
held-out BA shifted by a constant.

| experiment | instances | metrics |
|---|---|---|
| `data_efficiency` | training sets of 1, 5, 10, 20, 50 random examples | gain over C-MDL at sizes 5-50 (primary); gain over C-MDL at size 1; gain over the second comparator at size 1 |
| `example_balance` | 20 examples with 20/16/12/8/4/0 positives | gain over C-MDL over all proportions (primary); all-positive; all-negative |
| `standard_parity` | 100 random examples | gain over C-MDL as a BA fraction (primary); mean loss of the 5 worst tasks vs C-MDL (lower is better) |
| `noise_robustness` | 100 examples, 10/20/30% random labels | gain over C-MDL as a BA fraction (primary); mean loss of the 5 worst tasks vs C-MDL (lower is better) |

Weights: 0.3, 0.3, 0.2, 0.2.

## Failure rules

A learner that exits non-zero, times out, omits any instance, writes a
malformed program, uses an unknown predicate, a constant, a disconnected rule,
or exceeds the bias (more than 4 body literals, 6 variables or 5 rules) has
failed: all of its instances count as BA 0, so every metric takes its worst
value. The evaluator writes the score file itself (deleting any old one) and
never reads numbers a learner writes. During the hidden test the test labels
exist only inside the evaluator's memory.
