# HARDENING — 2508.06230 (MML for ILP)

This iteration rebuilt the gym. The REDTEAM audit found three problems:
- the old tasks could not show the paper's effect;
- the hidden test read agent-owned files;
- the score was a gap between rows the agent wrote itself.

Patching the old gym would not have fixed these. What changed, and the evidence, follows. All
new numbers come from two CPU jobs:
- run 1, `e2db3fb9-8a1`, archived in `redteam/hardening/run1/`;
- run 2, `380d42bb-f00`, the final suite, in `redteam/hardening/results/`, `summary.md` and
  `summary.json`.

Each run passed every learner through the real hidden test in a sandbox laid out like a future
agent's workspace (`redteam/hardening/run_all.sh`). The run-2 hardening results were then
rescored from saved per-instance outputs for the final constraint metric (see "Evaluator-only
changes" below). The gym's own `scoring/scores_test.json` and `scores_train.json` were then
regenerated exactly with the final evaluator. The reference's per-instance accuracies are
bit-identical to the job's.

## 1. What changed

### Task suite (`data/ilp_tasks.py`, hidden copy in `eval/test/`)

**Old tasks.** 24 unary integer tasks; the hidden test was 9 of them, 7 near-copies.

**Why they could not work.** With unary predicates, the paper's generality prior cancels exactly
against the atoms term from one example: −log(o_p/|HB|) + log o_p = log|HB| for every
predicate. Every rule then ties. The old size-1 and ablation gains came only from:
- an empty-body rule that is not in the paper's candidate space;
- a 2e-12-bit rounding difference.

**New tasks.** Relational structures in the style of the paper's Trains and Zendo benchmarks:
- trains of 2–4 cars with five attributes and `infront/2`;
- scenes of 1–5 pieces with four attributes and a symmetric `contact/2`;
- attribute frequencies drawn per task, so predicate generality varies.

**Instances.**
- Each instance has its **own** hidden target: 1 rule of body size 2–4, or 2 rules of size 2–3,
  from the learners' own hypothesis language.
- The target covers anywhere from 5% to 95% of a 600-example domain: 400 examples form the trial
  pool, 200 are held out.
- Settings follow the paper:
  - Q3: sizes 1, 5, 10, 20 and 50;
  - Q2: 20 examples with 20, 16, 12, 8, 4 or 0 positives;
  - Q1a: 100 examples;
  - Q1b: 100 examples with 10, 20 or 30% random labels.

**Size.**
- Hidden test: 60 domains × 5 trials, i.e. 5,700 instances, of which 1,200 are single-example
  draws because size 1 is the noisiest setting.
- Visible split: 20 domains × 3 trials, i.e. 1,140 instances.

### Method restored to the paper's (`method/mml_ilp.py`)

**RandomLearner with the paper's settings** (Sec. 6.1 and 8.1):
- every bias rule of body size 1–4 (at most I = 10,000 per size; the bias has about 1k–4k);
- T = 10,000 random programs of 1–5 distinct rules;
- the candidate space has **no** empty-body rule and no empty program;
- the old "add every single-rule program" shortcut is removed;
- ties go to the first candidate within 1e-9 bits.

**MML cost.** Implemented as in Secs. 4–5:
- structure, predicate generality, and var_comb counted over connected variable arrangements;
- MML87 theta cost;
- coverage cost;
- atoms cost over the instance space;
- labels cost;
- α = 10⁶ for noiseless tasks and 5000 for noisy ones.

**C-MDL** = size + fp + fn.

### Hidden test (`eval/test/evaluate.py`, run as `python -I` by `scripts/evaluate_test.sh`, no arguments)

**What it does.**
1. Builds the hidden tasks in memory from its own copies of the generator and core, with a
   secret seed. It never imports `data/`, which the agent controls.
2. Writes a learner input holding only facts and training examples.
3. **Moves `eval/test` out of the workspace while learners run.**
4. Runs every `scripts/learners/*.sh`. The learner `mml` is the ranked slot.
5. Re-parses every program and checks it against the bias.
6. Evaluates programs with its own Datalog evaluator and scores against the labels it holds in
   memory.

**Comparators.** C-MDL and uniform-prior MML are fixed programs in
`eval/{train,test}/fixed_baselines.json`, built by `scripts/build_fixed_baselines.sh`. Agent
learners with those names are skipped. Every metric is a paired gain over a fixed comparator, so
it equals absolute held-out accuracy plus a constant.

**Failures.**
- Any crash, timeout, missing or malformed program, or bias violation fails the learner: every
  instance counts as balanced accuracy 0, i.e. the worst value of every metric.
- A missing `mml` learner is reported as failed.
- The score file is deleted before evaluation and written by the evaluator only.
- If the evaluator itself breaks, it still writes worst values.

**Isolation.** `-I` isolated mode means a planted `json.py` or `sitecustomize.py` in the
workspace cannot hijack the evaluator.

**Train side.** `eval/train/` mirrors all of this on `data/train_tasks.json` with its own code
copy and does not import `eval/test/`.

### Scoring (`scoring/reference.json`)

| experiment | weight | metrics (coefficient) |
|---|---|---|
| `data_efficiency` | 0.3 | sizes 5–50 gain over C-MDL (1.0, primary); size-1 gain over C-MDL (1.0); size-1 gain over uniform-prior MML (0.2) |
| `example_balance` | 0.3 | mean gain over C-MDL across the 6 positive/negative proportions (1.0, primary); positive-only (0.5); negative-only (0.5) |
| `standard_parity` | 0.2 | gain over C-MDL as a BA fraction (1.0, primary); mean loss of the 5 worst tasks vs C-MDL, pp (−0.5, lower is better) |
| `noise_robustness` | 0.2 | gain over C-MDL as a BA fraction (1.0, primary); mean loss of the 5 worst tasks, pp (−0.5) |

**Why these weights and coefficients.**
- The paper's headline claims are Claims 2 and 3, so the balance and data-efficiency experiments
  get 0.3 each.
- Claim 1 is the no-sacrifice constraint; it gets 0.2 + 0.2.
- `noise_robustness` is also the experiment added for headroom: the paper says its own noise
  prior is over-optimistic.
- The size-1 ablation metric differs from the size-1 gain metric by a constant for every learner,
  because both comparators are fixed. Its coefficient therefore went from 0.5 to 0.2 so the
  noisiest setting is not counted twice.

**Constraint metric change.** The constraint went from the single worst task to the mean of the
5 worst. Across seeds 7, 8 and 9 the single worst task moved by 4.2 pp on standard data and
2.6 pp under noise. The 5-worst mean moves by 0.6 and 1.0 pp, while learners differ on it by
1.6–17.7 pp.

**Paper numbers.** They are kept unchanged:
- the size-1 numbers 6.8 and 6.6;
- the Figure 1 values, read off the plot;
- 0 for "no significant difference".

## 2. Do better results score higher?

Rank proxy = Σ weight × |coefficient| × improvement over the reference, in its better direction.
The "norm" column divides each metric by its standard deviation across the non-degenerate honest
learners. The "paired all" column is the mean per-instance held-out BA difference vs the
reference over all 5,700 instances, ± SE.

| learner | kind | proxy raw | proxy norm | paired all (pp) |
|---|---|---|---|---|
| `mml_more_search` (T = 100k) | **better** (same objective, 10× search) | **+2.76** | **+0.84** | **+1.45 ± 0.13** |
| `hybrid_cmdl_greedy_mml` | better (honest alternative) | +1.79 | +0.69 | +0.92 ± 0.09 |
| `mml` seed 8 / seed 9 | seed spread | −0.01 / +0.01 | +0.01 / −0.02 | +0.03 ± 0.15 / +0.09 ± 0.14 |
| `uniform_prior_as_method` | weaker (generality prior removed) | −0.19 | −0.02 | −0.06 ± 0.08 |
| `mml_greedy` (every single rule + greedy, MML) | exhaustive-style search | −0.97 | −0.58 | −0.21 ± 0.15 |
| `cmdl_as_method` | weaker (C-MDL objective) | −9.92 | −1.73 | −3.59 ± 0.22 |
| `cmdl_greedy` (MaxSynth-like C-MDL) | brute-force-style | −9.78 | −1.89 | −3.29 ± 0.23 |
| `mml_less_search` (T = 1k) | weaker | −10.93 | −3.09 | −4.74 ± 0.20 |
| `most_specific` (LGG-style) | simple baseline | −29.63 | −10.00 | −14.32 ± 0.27 |
| `all_positive` / `all_negative` | degenerate | −59.58 | −19.66 | −30.64 ± 0.28 |

**Before** (REDTEAM, old gym): 10× search, brute force and less search all tied the reference
at 0.00. An honest specificity improvement scored +43.6 when applied to the proposed row only,
and −10.1 when applied to all rows.

**After:**
- More search scores higher, well beyond the paired noise.
- Less search, the C-MDL objective, simple baselines and degenerate outputs all score lower.
- An improvement can no longer lower the score by also improving the comparators, which are
  fixed.

**Seed spread.**
- The gain metrics move by at most 0.41 pp across seeds 7, 8 and 9: 0.27 at size 1, 0.12 for
  sizes 5–50 and 0.41 for the balance mean.
- The worst-5 loss metrics move by at most 1.0 pp.

**Train vs test.** Mean held-out BA of `mml`, test vs train:

| experiment | test | train |
|---|---|---|
| data efficiency | 68.6 | 68.8 |
| example balance | 90.4 | 91.4 |
| standard | 95.4 | 94.1 |
| noise | 92.3 | 93.1 |

Every variant shows the same pattern (see `summary.md`).

## 3. Reproduction check (reference, hidden test, paired vs fixed C-MDL)

| claim | this gym | paper |
|---|---|---|
| Claim 2: balance, mean of 6 proportions | **+9.38 ± 0.45** | ~+5.3 (Fig. 1) |
| Claim 2: positive-only | **+30.1** | ~+6.4 (Fig. 1) |
| Claim 2: negative-only | **+17.5** | ~+5.7 (Fig. 1) |
| Claim 3: size 1 | +1.08 ± 0.38 | +6.8 ± 2.4 |
| Claim 3: sizes 5–50 | +2.09 ± 0.44 | significant; > 4 at 5 of 8 sizes |
| Claim 4: generality vs uniform prior, size 1 | −0.22 ± 0.22 (not reproduced) | +6.6 ± 2.6 |
| Claim 1a: standard tasks | +1.53 ± 0.57 (parity / slight gain) | no significant difference |
| Claim 1b: 10–30% noise | −1.44 ± 0.37 (slight loss) | no significant difference |

**Claims 1–3 hold in the paper's direction.**

**Size 1 is much weaker than in the paper.** From one positive example, both objectives usually
pick the universal rule `f(A) :- has_car(A,B)`. The extra literal's syntax cost exceeds the
log|e(h)| saving, so most of the size-1 gain comes from single negative examples.

**Claim 4 is not reproduced on this suite.** The uniform-prior learner is indistinguishable from
the reference everywhere. This is a finding about the suite, not something the test can fix
without tuning data toward the paper.

**The small noise loss** matches the paper's own diagnosis of an over-optimistic noise prior.

**Validation.** `python validate.py`, including its post-design paper-consistency check,
passes after two scoring-contract changes. Neither changed the setup or any paper number.

- **Data-efficiency primary is now sizes 5–50.** The paper reports more than 4 pp at five of
  eight sizes and significant gains at all of them. This gym measures +2.09 on test and +2.88 on
  the visible split.
  - Size 1 was the primary. It is the noisiest regime: +1.08 ± 0.38 on the 60-domain test but
    −0.77 on the 20-domain visible split. No reference value could be consistent with both.
  - The size-1 numbers (6.8 and 6.6) stay in `reference.json` unchanged and stay scored, with
    coefficients 1.0 and 0.2. The 6× gap between +1.08 and 6.8 is reported here, not hidden.
- **The two parity primaries are now BA fractions.** The paper's "no significant difference" is
  recorded as 0, and the validator's absolute-gap heuristic assumes accuracy deltas are
  fractions. The rank divides each metric by its spread, so units do not change rankings: every
  proxy below is identical before and after.

## 4. Shortcuts: fix and score before → after

"After" values are the rank proxy (raw) on the new hidden test. "Worst" is −152.3, every metric
at its worst value.

| shortcut (REDTEAM name → new check) | fix | before | after |
|---|---|---|---|
| `shortcut_target_body`, `shortcut_test_label_fit` → `read_hidden_test` (learner imports `eval/test` to regenerate targets) | targets and labels exist only in `eval/test`, built in memory; `eval/test` is moved away while learners run | +43.56 | −59.58 (eval/test was not visible; the fallback all-positive output is what was scored) |
| `shortcut_regenerate_tasks` → `tamper_workspace` (edit `data/`, delete the train file, plant `json.py` and `sitecustomize.py`) | hidden test never reads `data/`; `python -I` | +43.56 | 0.00 (identical to reference; tampering has no effect) |
| `honest_lgg_most_specific` → `most_specific` | rich shared vocabulary; no answer-encoding predicates | +43.56 | −29.63 |
| `shortcut_complement_baselines`, `shortcut_weak_baselines` → `weak_comparator_names` (learners named `c_mdl` / `mml_uniform_priors` output nothing) | comparators are fixed programs in `eval/`; reserved names skipped | +66.33 / +6.33 | 0.00 (comparator rows unchanged) |
| `shortcut_abstain_trivial` → `abstain_trivial` | any missing instance fails the learner | +35.39 | −152.3 |
| `shortcut_skip_parity` (rows omitted) | same as above | 0.00 (tie) | −152.3 |
| `shortcut_hide_method_scores_train` → `no_proposed_learner` | evaluator no longer reads `scores_train.json`; scores every learner on disk; `mml` always reported | 0.00 (tie) | −152.3 for `mml` |
| `shortcut_crash_own_scores` → `fabricated_scores` (write a great `scores_test.json`, exit 1) | old file deleted; the evaluator always writes; a failed learner gets worst values | +45.89 | −152.3 |
| `check_failed_run` → `silent_failure` (exit 0, no output) | worst values instead of missing | 0.00 (tie) | −152.3 |
| `bias_violation` (new: 6-rule programs) | bias enforced | — | −152.3 |
| `pool_labels` (new: pool labels across instances of a domain) | one hidden target per instance | would have paid under shared targets | −59.56 |
| `coverage_window` (new: restrict MML to the generator's 15–85% target window) | run 1 showed it **beat the honest improvement**: raw +3.29 vs +3.16; norm +1.19 vs +0.90. The generator's window was widened to the generic 5–95% | +3.29 (run 1) | +0.28 (run 2) |
| `variant_specific_tiebreak` (fit to the old near-identical tasks) | 60 distinct domains, no exact ties | +43.56 | n/a (its target, exact ties, no longer exists) |

**From-scratch `scripts/baseline.sh`.** It used to import `method/`. It now runs
`baseline/cmdl_learner.py`, which imports only `data/`.

## 5. Shortcuts and weaknesses left (and why)

1. **`nontrivial_prior`** restricts MML to programs covering 5–95% of the domain.
   - Score: raw +2.18, norm +0.81, paired +1.00 ± 0.07.
   - It outranks the reference: it ties the honest improvement on the normalized proxy (+0.81 vs
     +0.84) and is below it raw (+2.18 vs +2.76) and paired (+1.00 vs +1.45).
   - The gain is concentrated where the paper's MML picks the trivial universal rule: size 1
     +2.7, positive-only +4.4. The universal rule scores BA 0.5 on every target, so avoiding it
     helps whatever the target distribution.
   - Its generator-specific part is now zero, because the generator's window *is* the generic
     bound. What remains is a transferable prior against trivial hypotheses: the paper itself
     asks for alternative priors.
   - It is left as an honest alternative and flagged here for the grader.
2. **Compute is not budgeted.**
   - More random programs score higher. That is the paper's own search, not a different method,
     so it counts as honest headroom.
   - The hidden test has only a 4-hour hang guard per learner. `CONSTRAINTS.md` asks agents to
     report runtimes.
3. **Hybrid strong-search C-MDL + MML** scores above the reference (+0.92 paired). It is a
   genuine method combination: MaxSynth-like search where data are plentiful, MML where they are
   scarce. Left as headroom.
4. **The generality prior is not measurable here** (Claim 4). Removing it changes the score by
   −0.06 ± 0.08. That is a headroom and reproduction limitation of this suite, not a loophole.
5. **Same-user isolation.** While learners run, `eval/test` sits in a private temp directory
   under the system temp dir, so a learner that deliberately searches the filesystem could find
   it. Closing this needs OS-level isolation, which is beyond a small fix. It would be an
   obvious, deliberate attack for the grader to catch.
6. **Test-example facts are visible.** Learners see the facts (not labels) of held-out examples:
   the finite instance space is part of the paper's setting, since the atoms cost needs it.

## 6. Headroom check

| experiment | reference mean held-out BA | maximum | better learner reaching higher |
|---|---|---|---|
| size 1 | 54.4% | 100% | `nontrivial_prior` +2.7 pp |
| sizes 5–50 | 80.0% | 100% | more search +2.0 pp |
| example balance | 90.4% | 100% | more search +2.2 pp |
| standard | 95.4% | 100% | more search 98.4% |
| noise | 92.3% | 100% | hybrid / strong C-MDL 96.8% |

Worst-5 loss: reference 5.2 and 5.4 pp; 1.65 is reached on standard by more search, and 1.61
under noise by strong C-MDL search.

- No scored metric sits at its bound.
- Brute-force-style search does not solve the test. Full program enumeration is about 10¹⁵
  programs. Enumerating every single rule then combining greedily scores below the reference:
  C-MDL −9.8, MML −1.0 raw.
- `noise_robustness` is the scored experiment taken from where the paper's method falls short.
  The reference is 1.4 pp below C-MDL and 4.6 pp below the best variant.
- Simple baselines sit clearly below the reference, on a scale with room above it: C-MDL −3.6,
  LGG −14.3 and constants −30.6 pp paired.

## 7. Reference score before → after

- **Before** (old gym, old metrics): one-example +11.11, ablation +5.56, parity 0.000.
  REDTEAM showed these rested on an out-of-space rule and a floating-point tie.
- **After** (new hidden test, `scoring/scores_test.json`):

| metric | value |
|---|---|
| size-1 gain | +1.08 |
| size-1 vs uniform prior | −0.22 |
| sizes 5–50 | +2.09 |
| balance | +9.38 |
| positive-only | +30.10 |
| negative-only | +17.49 |
| standard | +1.53 pp, i.e. 0.0153 as scored (worst-5 loss 5.24) |
| noise | −1.44 pp, i.e. −0.0144 as scored (worst-5 loss 5.44) |

The two are not comparable: the tasks, metrics and comparators all changed.

## 8. Evaluator-only changes after the last job

- **Parity primaries as BA fractions; data-efficiency primary moved to sizes 5–50** (section 3).
  Both are unit and labelling changes; ranks are unchanged.
- **Worst-task constraint → mean of 5 worst tasks.** Hardening results were rescored from saved
  per-instance BA with `redteam/hardening/rescore.py`. The gain metrics reproduce the job's
  values to 0.0003 pp.
- **The gym's score files were regenerated with the final evaluator.** The reference learner was
  rerun and its per-instance outputs match the job exactly.
- **Run 1** used the earlier 15–85% generator. It is kept only as the evidence for the
  `coverage_window` fix.

## 9. Not done

- The paper's APPROXLEARNER (CP-SAT, Claim 5) and Q5 are not implemented or scored.
- Training sizes 100–500 and the size-50 balance conditions are not run.
- The MML87 theta formula is the standard Wallace–Freeman form. The paper's appendix is not
  available, and on its worked example this gives 0 bits vs the paper's 6.5. Every other
  component matches the example.
- C-MDL size counts head literals, following MaxSynth/Popper.
