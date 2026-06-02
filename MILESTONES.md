# Reproduction Milestones

**Current: secondary_claims**

## Progress Log

### [2026-06-02 04:20] - core_claim
- Verified an end-to-end container run that writes method artifacts and passes
  `python validate.py --compare`.
- Reproduced the central one-class imbalance claim on the tracked finite-domain
  ILP tasks: MML improves balanced accuracy over C-MDL on positive-only and
  negative-only splits while preserving the pairwise-loss constraint.

### [2026-06-02 04:35] - core_claim_plus
- Added and validated additional coverage for one-example data efficiency and
  the predicate-generality-prior ablation.
- Confirmed compute job `df059fee-890` reran the current adjusted package in
  the container, regenerated `checkpoints/mml_ilp/results.json` and
  `scoring/scores.json`, and passed `python validate.py --compare`.

### [2026-06-02 04:50] - secondary_claims
- Re-audited `method/`, `eval/`, `data/`, scripts, and scoring files as a
  continuation agent.
- Confirmed the implementation is the paper's actual RANDOMLEARNER-style
  finite-domain MML/C-MDL hypothesis scoring, not a surrogate model.
- Confirmed `scoring/scores.json` is regenerated from method artifacts by an
  evaluator that does not import from `method/`.
- Promoted the milestone because the validated run covers the core one-class
  claim plus secondary data-efficiency and predicate-generality-prior claims on
  the tracked scaled ILP tasks.

## Stop Justification
- Completed at milestone `secondary_claims`.
