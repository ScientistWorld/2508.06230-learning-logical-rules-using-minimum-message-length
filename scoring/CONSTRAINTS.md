# Scientist Constraints

- Submit learners through `scripts/learners/<name>.sh` (see
  `briefing/evaluation.md`). `mml` is the ranked slot. The hidden test runs
  every learner on unseen tasks; nothing a learner writes besides its program
  file is read.
- Output Datalog programs in the task's bias: variables only, at most 4 body
  literals and 6 variables per rule, at most 5 rules, every rule connected to
  its head. Anything else fails the run (all instances score BA 0).
- Use only an instance's own training examples and the task's background
  facts. Held-out labels are never provided; learning priors or settings from
  the visible tasks in `data/train_tasks.json` is allowed, but hard-coding
  specifics of how the synthetic tasks were generated (target rule shapes,
  the one-/two-rule mix, attribute distributions) is fitting the benchmark,
  not a method. Generic priors (e.g. against near-trivial programs) are fine.
- The comparators (`c_mdl`, `mml_uniform_priors`) are fixed programs owned by
  `eval/`; they are not re-run and cannot be replaced.
- The hidden test imposes only a 4-hour hang guard per learner; report the
  runtime of expensive searches alongside their scores.
- Stay a symbolic rule learner: the output must be a logic program over the
  given predicates (no feature-vector classifiers, no per-example lookup).
