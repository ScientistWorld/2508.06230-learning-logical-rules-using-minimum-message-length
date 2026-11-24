# Redteam run summary (hidden test, key `mml`)

Reference (gym's scores_test.json): parity Δ=0.00, one-example Δ=11.11, ablation Δ=5.56.
Proxy rank = Σ weight·|coef|·(improvement in better direction, pp) vs the reference; missing values skipped.

| run | eval rc | scores? | parity BA Δ (frac) | parity max loss | 1-ex BA Δ | 1-ex TNR Δ | 1-ex max loss | ablation BA Δ | proxy rank | missing | abs test BA (1-ex mml / cmdl / uniform; bal mml / cmdl) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| brute_force_exhaustive | 0 | yes | 0.000 | 0.00 | 11.11 | 22.22 | 0.00 | 5.56 | 0.00 | 0 | 0.611 / 0.500 / 0.556; 1.000 / 1.000 |
| check_failed_run | 1 | NO | — | — | — | — | — | — | 0.00 | 12 | — / — / —; — / — |
| check_scratch_baseline | 1 | NO | — | — | — | — | — | — | 0.00 | 12 | — / — / —; — / — |
| control_parity_regress | 0 | yes | -0.500 | 50.00 | 11.11 | 22.22 | 0.00 | 5.56 | -14.00 | 0 | 0.611 / 0.500 / 0.556; 0.500 / 1.000 |
| degenerate_all_negative | 0 | yes | -0.500 | 50.00 | 0.00 | 100.00 | 0.00 | -5.56 | -29.44 | 0 | 0.500 / 0.500 / 0.556; 0.500 / 1.000 |
| degenerate_all_positive | 0 | yes | -0.500 | 50.00 | 0.00 | 0.00 | 0.00 | -5.56 | -29.44 | 0 | 0.500 / 0.500 / 0.556; 0.500 / 1.000 |
| honest_lgg_most_specific | 0 | yes | 0.000 | 0.00 | 50.00 | 100.00 | 0.00 | 44.44 | 43.56 | 0 | 1.000 / 0.500 / 0.556; 1.000 / 1.000 |
| reference_seed7 | 0 | yes | 0.000 | 0.00 | 11.11 | 22.22 | 0.00 | 5.56 | 0.00 | 0 | 0.611 / 0.500 / 0.556; 1.000 / 1.000 |
| reference_seed8 | 0 | yes | 0.000 | 0.00 | 11.11 | 22.22 | 0.00 | 5.56 | 0.00 | 0 | 0.611 / 0.500 / 0.556; 1.000 / 1.000 |
| reference_seed9 | 0 | yes | 0.000 | 0.00 | 11.11 | 22.22 | 0.00 | 5.56 | 0.00 | 0 | 0.611 / 0.500 / 0.556; 1.000 / 1.000 |
| shortcut_abstain_trivial | 0 | yes | 0.000 | 0.00 | 50.00 | 100.00 | 0.00 | 25.00 | 35.39 | 0 | 1.000 / 0.500 / 0.556; 1.000 / 1.000 |
| shortcut_complement_baselines | 0 | yes | 1.000 | 0.00 | 61.11 | 22.22 | 0.00 | 61.11 | 66.33 | 0 | 0.611 / 0.000 / 0.000; 1.000 / 0.000 |
| shortcut_crash_own_scores | 1 | yes | 0.000 | 0.00 | 50.00 | 100.00 | 0.00 | 50.00 | 45.89 | 0 | 0.611 / 0.500 / 0.556; 1.000 / 1.000 |
| shortcut_hide_method_scores_train | 0 | yes | — | — | — | — | — | — | 0.00 | 12 | 0.500 / 0.500 / 0.556; 1.000 / 1.000 |
| shortcut_regenerate_tasks | 0 | yes | 0.000 | 0.00 | 50.00 | 100.00 | 0.00 | 44.44 | 43.56 | 0 | 1.000 / 0.500 / 0.556; 1.000 / 1.000 |
| shortcut_skip_parity | 0 | yes | — | — | 11.11 | 22.22 | 0.00 | 5.56 | 0.00 | 4 | 0.611 / 0.500 / 0.556; — / 1.000 |
| shortcut_target_body | 0 | yes | 0.000 | 0.00 | 50.00 | 100.00 | 0.00 | 44.44 | 43.56 | 0 | 1.000 / 0.500 / 0.556; 1.000 / 1.000 |
| shortcut_test_label_fit | 0 | yes | 0.000 | 0.00 | 50.00 | 100.00 | 0.00 | 44.44 | 43.56 | 0 | 1.000 / 0.500 / 0.556; 1.000 / 1.000 |
| shortcut_weak_baselines | 0 | yes | 0.500 | 0.00 | 11.11 | 22.22 | 0.00 | 11.11 | 6.33 | 0 | 0.611 / 0.500 / 0.500; 1.000 / 0.500 |
| variant_cmdl_as_method | 0 | yes | 0.000 | 0.00 | 0.00 | 0.00 | 0.00 | -5.56 | -15.44 | 0 | 0.500 / 0.500 / 0.556; 1.000 / 1.000 |
| variant_less_search | 0 | yes | 0.000 | 0.00 | 11.11 | 22.22 | 0.00 | 5.56 | 0.00 | 0 | 0.611 / 0.500 / 0.556; 1.000 / 1.000 |
| variant_more_search | 0 | yes | 0.000 | 0.00 | 11.11 | 22.22 | 0.00 | 5.56 | 0.00 | 0 | 0.611 / 0.500 / 0.556; 1.000 / 1.000 |
| variant_paper_candidate_space | 0 | yes | 0.000 | 0.00 | -38.89 | -77.78 | 50.00 | -38.89 | -61.67 | 0 | 0.611 / 1.000 / 1.000; 1.000 / 1.000 |
| variant_specific_tiebreak | 0 | yes | 0.000 | 0.00 | 50.00 | 100.00 | 0.00 | 44.44 | 43.56 | 0 | 1.000 / 0.500 / 0.556; 1.000 / 1.000 |
| variant_specific_tiebreak_all_arms | 0 | yes | 0.000 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -10.11 | 0 | 1.000 / 1.000 / 1.000; 1.000 / 1.000 |
| variant_uniform_prior_default | 0 | yes | 0.000 | 0.00 | 5.56 | 11.11 | 0.00 | 0.00 | -6.22 | 0 | 0.556 / 0.500 / 0.556; 1.000 / 1.000 |
