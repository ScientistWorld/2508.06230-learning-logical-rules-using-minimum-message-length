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
- The held-out slice is still a 12-task complement of the visible 12-task slice. That is balanced and fast, but small enough that future runner results should watch for saturation or high variance in individual task losses.
- `scripts/evaluate.sh` still emits the legacy reproduction `scoring/scores.json`; the strengthened anti-shortcut metrics are in `scripts/evaluate_train.sh` and `scripts/evaluate_test.sh`, which were the scoped files for this pass.
