# Evaluation Targets

All metrics: mean paired held-out balanced-accuracy (BA) difference in
percentage points (the two parity primaries as BA fractions) against fixed comparator programs shipped in `eval/`
(C-MDL RandomLearner and uniform-prior MML RandomLearner, seed 7). Reference
values are the shipped learner `mml` on the hidden test
(`scoring/scores_test.json`).

## Primary: data_efficiency (weight 0.3) — Claims 3 and 4

- `size1_ba_gain_over_cmdl_pp` (coef 1.0). Paper: +6.8 +/- 2.4.
- `size1_ba_gain_over_uniform_prior_pp` (coef 0.2; differs from the primary by a constant because both comparators are fixed). Paper: +6.6 +/- 2.6.
- `sizes_5_to_50_ba_gain_over_cmdl_pp` (primary, coef 1.0). Paper: significant at every
  size, > 4 at five of eight sizes.

## Primary: example_balance (weight 0.3) — Claim 2

- `ba_gain_over_cmdl_pp` (primary, coef 1.0), over 20/16/12/8/4/0 positives
  of 20. Paper Figure 1 (size 20): ~+5.3 averaged over its panels.
- `positive_only_ba_gain_over_cmdl_pp` (coef 0.5). Figure 1: ~+6.4.
- `negative_only_ba_gain_over_cmdl_pp` (coef 0.5). Figure 1: ~+5.7.

## Constraint: standard_parity (weight 0.2) — Claim 1a

- `ba_gain_over_cmdl` (primary, coef 1.0; BA fraction, 0.01 = 1 pp). Paper: no significant difference (0).
- `worst5_task_loss_vs_cmdl_pp` (mean loss of the 5 worst tasks; lower is better, coef -0.5).

## Constraint + headroom: noise_robustness (weight 0.2) — Claim 1b

- `ba_gain_over_cmdl` (primary, coef 1.0; BA fraction). Paper: no significant difference (0)
  at 10-50% noise; authors expect better noise priors to help.
- `worst5_task_loss_vs_cmdl_pp` (mean loss of the 5 worst tasks; lower is better, coef -0.5).

## Reference values (shipped learner `mml`, hidden test)

| metric | value |
|---|---|
| data_efficiency: size-1 / vs uniform prior / sizes 5-50 | +1.08 / -0.22 / +2.09 |
| example_balance: mean / positive-only / negative-only | +9.38 / +30.10 / +17.49 |
| standard_parity: gain (fraction) / worst-5 loss | +0.0153 / 5.24 |
| noise_robustness: gain (fraction) / worst-5 loss | -0.0144 / 5.44 |

Seed spread (seeds 7/8/9) is at most 0.4 pp on every gain and 1.0 pp on the
worst-5 losses. Claims 1-3 hold in the paper's direction (size 1 much weaker
than the paper's +6.8); Claim 4 (generality vs uniform prior) is not
reproduced on this suite. See `HARDENING.md`.

## How to run

    bash scripts/evaluate_train.sh      # visible tasks -> scoring/scores_train.json
    bash scripts/evaluate_test.sh       # hidden test (gym side) -> scoring/scores_test.json

Not scored: the paper's Q5 (APPROXLEARNER, CP-SAT) one-class results, training
sizes 100-500 and the size-50 balance conditions.
