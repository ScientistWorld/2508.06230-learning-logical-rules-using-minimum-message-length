> **Superseded.** These notes describe the pre-hardening gym (unary integer tasks, artifact-based scoring). The current design is described in `HARDENING.md` and `briefing/evaluation.md`.

# Train/Test Evaluation Design Notes

## What I Checked

- Compared `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh` for copy-paste mistakes. The test wrapper points at `eval/test/` and writes `scoring/scores_test.json`; the train wrapper points at `eval/train/` and writes `scoring/scores_train.json`.
- Checked that `eval/train/` and `eval/test/` read method output artifacts rather than importing from `method/` or regenerating the experiment inline.
- Grepped for train/test cross-imports and paper-agreement metric names. No cross-imports or forbidden paper-fit metrics were found.
- Confirmed no `scoring/scores_train.json` or `scoring/scores_test.json` stubs exist.
- Ran `bash -n` on both train/test wrapper scripts.

## What Changed

- Removed the method-specific default artifact path from `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh`. With no arguments, both now score result artifacts discovered under `checkpoints/`; explicit artifact paths still work.
- Updated both split evaluators to discover one or more `results.json` artifacts from the supplied paths and combine their method rows. This makes future method variants less likely to be silently skipped.
- Added `tpr_delta_pct` and `tnr_delta_pct` metrics to all train/test experiments. These expose all-positive, all-negative, overly broad, and overly conservative shortcut behavior that can be hidden by a single balanced-accuracy delta.
- Added `max_pairwise_loss_pct` to the one-example and prior-ablation split scoring. This penalizes average improvements that sacrifice specific task types.
- Added required `description` fields to every metric in `scoring/reference.json` and adjusted pairwise-loss coefficients from `-0.2` to `-0.25` on the positive/negative balance experiments to make regressions more visible.

## Runtime Concerns For The Runner

- I did not run the evaluators or produce train/test scores in this iteration, by instruction. The next runner should verify that the strengthened metrics are emitted for every method key and that `validate.py` accepts the resulting split score files.
- First real scoring run completed successfully, but `validate.py` rejected the split because three primary metrics were identical between train and test. Per-task inspection showed this came from a too-symmetric 12/12 task partition, not from a wrapper copy-paste bug.
- The split now uses a disjoint 10-task visible slice and 14-task held-out complement. This keeps every held-out task out of `eval/train/` while breaking the symmetry that made primary-metric train/test gaps collapse to zero.
- The rerun after repartitioning passed `python validate.py`. Final MML primary train/test deltas are: positive-only 10.00/14.29, negative-only 49.33/49.52, one-example 5.00/10.71, and prior-ablation 5.00/7.14 percentage points.
- `scripts/evaluate.sh` still emits the legacy reproduction `scoring/scores.json`; the strengthened anti-shortcut metrics are in `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh`, which were the scoped files for this pass.
