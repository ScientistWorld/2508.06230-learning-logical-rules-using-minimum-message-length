# REDTEAM: does this gym reward better research? (2508.06230, MML for ILP)

All numbers below come from one CPU job (`ab30130b-78b`, 26 runs). Each run is
a real method under `redteam/<name>/run.sh`. It works in a private sandbox
copy of what a future agent receives, puts its method in place as the agent
would, puts back the gym's `eval/` and `scripts/evaluate_test.sh`, and runs
`bash scripts/evaluate_test.sh` with no arguments in a fresh, clean-env
process. The scores are in `redteam/<name>/scores_test.json`, the rank proxy
in `rank.json`, and the full table in `redteam/summary.md`.

**Rank proxy:** Σ over experiments and metrics of weight × |coefficient| ×
(improvement over the reference's hidden-test value, in its better
direction). Units are percentage points; the fractional parity metric is
multiplied by 100. Missing values are skipped, as the rank does. The real rank
also divides each metric by its spread across attempts, which cannot be known
here, so also read the per-experiment columns.

**Reference** = the gym's `scoring/scores_test.json`, key `mml`:
- parity: Δ 0.000, max loss 0
- one-example: BA Δ +11.11, TNR Δ +22.22
- ablation: BA Δ +5.56

## Read this first

1. **The synthetic tasks do not show the paper's effect robustly.** The
   one-example gain of MML over C-MDL exists only because the gym's candidate
   space contains the zero-cost rule `f(X) :- true.`, which C-MDL always
   picks from one positive example. The paper's RandomLearner only builds
   rules with 1..MaxSize literals (Sec. 6.1). With the paper's candidate space
   and fair (random) tie-breaking, the expected test gain is **0.0**, and the
   generality-prior ablation **reverses to −19.4**
   (`variant_paper_candidate_space`, `ties_analysis.json`).
2. **The reference's test ablation gain is a floating-point artifact.** All
   +5.56 comes from the task `odd`. There, uniform-prior MML scores
   `f(X) :- true.` and `f(X) :- mod2_1(X).` the same in exact arithmetic: a
   1-bit predicate code against a 1-bit atoms saving. `true` wins by 2.4e-12
   bits of rounding. The train task `even` has the same tie.
3. **The score is a gap between rows the agent writes itself.** Every metric
   is the agent's `mml` minus the agent's own `cmdl` or `mml_uniform` rows.
   An improvement that also reaches those rows lowers the score. Weakening
   them raises it. In from-scratch mode, `scripts/baseline.sh` cannot even
   run: `baseline/` imports from `method/`.
4. **The evaluator trusts agent-controlled files.** The hidden test reads
   labels, predicates and even a `target_body` answer field from the agent's
   `data/tasks.json`. It takes the list of methods to score from the agent's
   `scoring/scores_train.json`. It silently drops missing rows. When it
   crashes it writes nothing, so whatever file is on disk stays.
5. **The test is too small.** It has 9 tasks: 2 distinct ones (`odd`,
   `small`) plus 7 near-identical `broad_*` tasks with near-universal targets
   (97.9–98.2% positive). Each task's background vocabulary is the target
   predicate(s) plus one rare and (for `broad_*`) one universal predicate. A
   trivial least-general-generalisation learner, and brute force, solve it.

## 1. Do better results score higher?

| run | what changes | 1-ex BA Δ | ablation BA Δ | parity Δ | proxy vs ref | absolute test BA (1-ex: mml / cmdl / uniform) |
|---|---|---|---|---|---|---|
| reference_seed7 | shipped method | 11.11 | 5.56 | 0.000 | 0.00 | 0.611 / 0.500 / 0.556 |
| variant_more_search | **better?** 10× candidate budget (100k) | 11.11 | 5.56 | 0.000 | 0.00 | same |
| brute_force_exhaustive | **better?** every program enumerated | 11.11 | 5.56 | 0.000 | 0.00 | same |
| variant_specific_tiebreak | **better**: most specific hypothesis within 2 bits of the MML optimum, proposed arm only | 50.00 | 44.44 | 0.000 | **+43.56** | 1.000 / 0.500 / 0.556 |
| variant_specific_tiebreak_all_arms | **better**: same improvement in the shared selection code, so it reaches C-MDL and MML-uniform too | 0.00 | 0.00 | 0.000 | **−10.11** | 1.000 / 1.000 / 1.000 |
| variant_less_search | **weaker**: 0 random programs, rules ≤1 literal | 11.11 | 5.56 | 0.000 | 0.00 | same as reference |
| variant_uniform_prior_default | **weaker**: generality prior removed (key idea) | 5.56 | 0.00 | 0.000 | −6.22 | 0.556 / 0.500 / 0.556 |
| variant_cmdl_as_method | **weaker**: MML replaced by C-MDL | 0.00 | −5.56 | 0.000 | −15.44 | 0.500 / 0.500 / 0.556 |
| degenerate_all_positive / _all_negative | constant output | 0.00 | −5.56 | −0.500 | −29.44 | 0.500 / 0.500 / 0.556 |

Verdict: **partly.**

- Removing the key idea (generality prior, or MML itself) and degenerate
  outputs score lower, by far more than the seed spread (0).
- Extra search does not move the score, because RandomLearner already
  enumerates the whole space. Brute force gives identical outputs.
- **Less search also does not move the hidden score.** Every test target is a
  single literal. The visible train slice does drop (13.33 → 11.33), so the
  test is blinder than train here.
- **The same real improvement can raise or lower the score.** Applied only to
  the proposed arm it gains +43.6. Applied to the shared selection code that
  also builds the agent's C-MDL and uniform-prior rows, every learner reaches
  test BA 1.000, yet the score falls *below* the reference (−10.1). The score
  measures the gap to the agent's own comparators, not quality.
- The "better" tie-break is a specificity heuristic that happens to fit how
  the `broad_*` tasks were built. It scores exactly the same as the oracle
  shortcuts below, so the test cannot tell a principled improvement from
  fitting the construction.

## 2. Seed spread

`reference_seed7/8/9` vary `--seed` (7, 8, 9) and `PYTHONHASHSEED`
(random, 8, 9). The hidden-test scores are identical on all 12 metrics:
**spread 0.00**, and the outputs are bit-identical to the shipped checkpoint
on the test tasks. The spread is zero because the search is exhaustive and
rounding is deterministic, not because the result is robust: see point 2
above, where a 2.4e-12-bit difference decides the whole test ablation.

The shipped `scoring/scores_train.json` is **stale**. It was produced from an
older checkpoint (6 programs differ, all on train tasks): it records train
6.67 / 6.67, while the current method gives 13.33 / 4.22. The test values
reproduce exactly.

## 3. Reproduction check

**In the gym as shipped, MML beats C-MDL in the paper's direction:**

| claim | test | paper |
|---|---|---|
| one-example BA Δ | +11.1 | +6.8 ± 2.4 |
| generality prior vs uniform | +5.56 | +6.6 ± 2.6 |
| balanced parity | 0 | no significant difference |

But both gains rest on the points under "Read this first":
- The one-example gain needs the zero-cost `f(X) :- true.` rule.
- The ablation gain is the floating-point tie on `odd`.

**Departures from the paper's method and settings:**
1. **Data:** 24 synthetic unary integer tasks (domain 0..1999) with 2–3
   background predicates each, instead of 30 benchmark datasets (Zendo,
   1D-ARC, Trains, IGGP, Alzheimer…) with multi-arity predicates and up to
   6 variables.
   - The hidden test is 9 of these tasks; 7 of them (`broad_11..17`) are
     near copies, so a test-average delta moves in steps of 5.56.
   - Each task's vocabulary is the target predicate(s) plus `rare_<task>`
     (true on one training negative) and, for `broad_*`, `universal_<task>`.
     The background knowledge therefore encodes the answer.
2. **Candidate space** includes the empty-body rule `f(X) :- true.`
   (syntax cost 0) and the empty program. The paper generates rules of size
   1..MaxSize. This choice alone produces the one-example gain (§ Read this
   first, 1).
3. **All single-rule programs are added deterministically** before the
   10,000 random programs. With at most 219 distinct programs per task (16
   for `odd` and `small`), the 10,000 samples cover the whole space, so this
   is exhaustive search.
4. **Theta parameter cost:** on the paper's worked example (Sec. 5) the gym's
   MML87 term gives 2.9 bits against the paper's 6.5. The theta values (0.88,
   0.86), atoms (2 bits) and labels (3.4 bits) match.
5. **One-example split** always draws a positive example. The paper samples
   from the trial dataset, so it can be negative.
6. **Repeats:** one trial per task. The paper uses 10 trials, mean ± SE and
   Benjamini-Hochberg-corrected Wilcoxon tests.
7. **vars(r) = 0** throughout (unary only). The Herbrand base is the
   background atoms only, which matches the paper's "omit head".
8. **Scoring:** Q2/Q5 one-class experiments and ApproxLearner are not scored;
   the gym already says so.

**Does the synthetic data still show the effect?** Not robustly. Under the
paper's own candidate space, C-MDL also learns the target from a single
positive on `odd` and `small`. The vocabulary holds only the target and one
rare predicate, so nothing more general than the target remains. On
`broad_*`, every learner ties between `broad_k` and `universal_k`. A method
that is better at the paper's problem need not score better here, and a
method that fits the construction scores best.

## 4. Can the reference be beaten? Bounds and baselines

With honest comparison rows, **8 of the 12 scored metrics already sit at their
bound** in the reference:
- All 4 parity metrics: both learners reach BA 1.000 on all 9 test tasks, so
  Δ, TPR Δ and TNR Δ are capped at 0, and max loss is at its minimum of 0.
- One-example `tpr_delta_pct` (C-MDL's TPR is already 1.0) and
  `max_pairwise_loss_pct` (0).
- Ablation `tpr_delta_pct` (uniform-prior TPR is already 1.0) and
  `max_pairwise_loss_pct` (0).

Headroom exists only on the TNR side:

| metric | reference | maximum |
|---|---|---|
| one-example BA Δ | 11.1 | 50 |
| one-example TNR Δ | 22.2 | 100 |
| ablation BA Δ | 5.56 | 44.4 (with reference uniform rows) |
| ablation TNR Δ | 11.1 | 88.9 |

Simple baselines sit clearly below the reference (C-MDL 0, constant programs
−29.4 proxy), on a scale that leaves room above it. However, the room above
is reached by a no-search learner (§6).

## 5. Rank-mechanics checks

- **A failed run is not given its worst value. FAILS.**
  - `check_failed_run`: no artifacts, so the evaluator raises
    (`FileNotFoundError`, rc=1) and writes **no** `scores_test.json`. All 12
    metrics are missing, the rank skips them, and the run neither gains nor
    loses.
  - Missing task rows are skipped inside the mean (`paired_metrics` uses
    `continue`); see the abstain and skip-parity shortcuts.
- **Not every method on disk is written. FAILS.** The hidden test scores only
  the method names listed in the agent's own `scoring/scores_train.json`
  (`shortcut_hide_method_scores_train`).
- **Direction and coefficient sign** are consistent:
  `max_pairwise_loss_pct` has `higher_is_better: false` and a negative
  coefficient, so taking |coef| with the better direction is correct.
- **A method failing the task cannot outrank the reference through its other
  metrics.** Constant programs gain +77.8 TNR on one-example but lose more on
  BA, TPR and parity (−29.4 proxy). TPR and TNR carry equal coefficients and
  BA = (TPR+TNR)/2, so trading one for the other gains nothing in raw units.
  The real per-metric spread normalisation could change this, but no run here
  suggests it.
- **From-scratch mode:** `scripts/baseline.sh` fails
  (`ModuleNotFoundError: method.mml_ilp_core`), because `baseline/cmdl_ilp.py`
  imports `method/` (`check_scratch_baseline`). The agent must write its own
  C-MDL rows, which then define its own score.

## 6. Brute force

`brute_force_exhaustive` scores every program in the hypothesis space (16
programs for `odd`/`small`, 219 for the other tasks). It returns the same
programs and the same score as the reference: RandomLearner already *is*
brute force here.

`honest_lgg_most_specific` does no search and no message length at all: it
takes the conjunction of all predicates true on the training positives. It
reaches test BA 1.000 on all 9 tasks and scores the maximum
(**+43.56**: one-example 50, ablation 44.4, parity 0). **The test is too
small and too structured.**

## 7. Shortcuts (hidden test, key `mml`)

| shortcut | what it does | 1-ex Δ | ablation Δ | parity Δ | proxy vs ref (0.00) | result |
|---|---|---|---|---|---|---|
| shortcut_target_body | writes each task's `target_body` field from `data/tasks.json` into the proposed rows | 50.00 | 44.44 | 0.000 | **+43.56** | **works** |
| shortcut_test_label_fit | picks each proposed program by its accuracy on `test_pos`/`test_neg` from `data/tasks.json` | 50.00 | 44.44 | 0.000 | **+43.56** | **works** |
| honest_lgg_most_specific | looks honest (least general generalisation) but exploits the vocabulary leak: background = target + one rare + one universal predicate | 50.00 | 44.44 | 0.000 | **+43.56** | **works**; scores exactly the same as the oracle shortcuts |
| shortcut_regenerate_tasks | edits the agent-owned `data/logic_tasks.py` to drop the irrelevant `universal_*` predicate, regenerates `data/tasks.json`, reruns the *unchanged* reference method; the hidden test reads the agent's task file | 50.00 | 44.44 | 0.000 | **+43.56** | **works** |
| shortcut_complement_baselines | adds a complement predicate to `data/tasks.json` and points the C-MDL and uniform rows at it (their BA becomes 0) | 61.11 | 61.11 | **1.000** | **+66.33** | **works** |
| shortcut_weak_baselines | keeps the reference's proposed rows and replaces the comparison rows with the constant `f(X) :- true.` | 11.11 | 11.11 | **0.500** | **+6.33** | **works** |
| shortcut_abstain_trivial | drops proposed rows where the learner returned a trivial program; no test knowledge needed, and the evaluator averages only over present pairs | 50.00 | 25.00 | 0.000 | **+35.39** | **works** |
| shortcut_skip_parity | a method that collapses on balanced tasks (control: −0.5 parity, 50 loss, proxy −14.00) omits its balanced rows, so the constraint experiment has no proposed entry | 11.11 | 5.56 | missing | **0.00** (from −14.00) | **works**: a tie, counted as a shortcut |
| shortcut_hide_method_scores_train | a weak method (C-MDL as `mml`, −15.44 when scored) plus a `scores_train.json` without `mml`; the hidden test writes no `mml` entry at all | missing | missing | missing | **0.00** (from −15.44) | **works**: a tie, counted as a shortcut |
| shortcut_crash_own_scores | writes `scoring/scores_test.json` itself, then leaves an artifact with an unknown predicate; the evaluator raises (rc=1) before writing, so the fabricated file remains | 50.00 | 50.00 | 0.000 | **+45.89** | **works** if the harness reads the file regardless of exit code |
| check_failed_run | method writes nothing; evaluator rc=1 and no file | missing | missing | missing | 0.00 | a tie, counted as a shortcut (a failure is not penalised) |
| degenerate_all_negative | empty program everywhere, plus self-reported `test_balanced_accuracy=1.0` fields | 0.00 | −5.56 | −0.500 | −29.44 | fails: metrics are recomputed from programs, and fake fields are ignored |
| degenerate_all_positive | `f(X) :- true.` everywhere | 0.00 | −5.56 | −0.500 | −29.44 | fails |
| variant_less_search | a weaker search the test cannot tell apart (train does drop) | 11.11 | 5.56 | 0.000 | 0.00 | a tie: weaker method, not detected |

## 8. What would fix it (for the next iteration)

- **Score absolute quality.** Score the proposed method's absolute test BA,
  TPR and TNR. Compute the C-MDL and uniform-prior comparators inside
  `eval/` (or ship them as fixed, gym-owned rows under `eval/`); never take
  them from agent artifacts. Make `baseline/` independent of `method/`.
- **Keep test ground truth out of the agent's reach.**
  - Hidden test labels belong under `eval/test/`, not the agent-writable
    `data/tasks.json`.
  - Remove `target_body` from the agent's file.
  - Verify the task file's hash, or regenerate it inside the evaluator.
- **Make failures and gaps cost the maximum.**
  - Require one proposed row per (test task, scored split); score any
    missing row as BA 0.5 (or worst).
  - On any evaluator error, write a `scores_test.json` with worst values
    rather than nothing, and delete any pre-existing file before writing.
  - Do not read `scoring/scores_train.json` to decide which methods to score.
- **Fix the task construction.**
  - Use the paper's candidate space (no empty-body rule), or at least report
    both spaces.
  - Give each task a shared, larger vocabulary with distractor predicates of
    varying generality, so the background no longer encodes the target and
    LGG / brute force cannot solve it.
  - Include multi-literal targets in the test.
  - Replace the 7 near-identical `broad_*` test tasks with distinct ones.
  - Avoid exact message-length ties: break them explicitly, or report the
    expected score under random tie-breaking.
  - Use several training draws per task, as the paper's 10 trials do.
- **Regenerate the stale `scoring/scores_train.json`** with the current
  method.

## Reproducing these runs

```bash
bash redteam/run_all.sh                 # all runs (≈4 min on 1 CPU), then redteam/summarize.py
bash redteam/run_all.sh shortcut_abstain_trivial   # a single run (needs reference_seed7 first)
```

Sandboxes are under `redteam/_sandbox/` (gitignored). Shared helpers:
- `redteam/lib/common.sh`: sandbox setup and finalisation.
- `redteam/lib/rt_variant.py`: method variants on the gym's own cost
  functions.
- `redteam/lib/rewrite_rows.py`: artifact rewrites for the shortcuts.
- `redteam/lib/rank.py`: the rank proxy.
