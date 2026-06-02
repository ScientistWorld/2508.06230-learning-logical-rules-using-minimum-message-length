# Reproduction Milestones

**Current: core_claim_plus**

## Progress Log

### [2026-06-02 04:07] - core_claim_plus
- Audited the existing scaled MML ILP reproduction and confirmed it implements the paper's RANDOMLEARNER-style MML/C-MDL hypothesis scoring rather than a surrogate.
- Reviewed compute job `df059fee-890`, which reran the current adjusted reproduction in the container, regenerated method artifacts and `scoring/scores.json`, and passed `python validate.py --compare`.
- Restored `core_claim_plus` because the verified scores support the central one-class balance claim plus the data-efficiency and generality-prior ablation claims on the tracked finite-domain substitute tasks.

## Stop Justification
- Completed at milestone `core_claim_plus`.
