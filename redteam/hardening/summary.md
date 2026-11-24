# Hardening runs (hidden test)

Values are pp of held-out balanced accuracy relative to the fixed C-MDL comparator (losses: worst task, lower is better). Rank proxies are relative to the shipped `mml` learner.

| scenario | learner | failed | 1ex | 1ex-unif | 5-50 | bal | pos-only | neg-only | std | std-loss | noise | noise-loss | proxy raw | proxy norm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abstain_trivial | mml | yes | -54.05 | -54.68 | -79.72 | -80.35 | -52.69 | -68.07 | -95.09 | 100.00 | -94.42 | 99.37 | -158.61 | -19.22 |
| bias_violation | mml | yes | -54.05 | -54.68 | -79.72 | -80.35 | -52.69 | -68.07 | -95.09 | 100.00 | -94.42 | 99.37 | -158.61 | -19.22 |
| exhaustive | cmdl_greedy |  | -4.05 | -4.68 | 1.22 | 1.46 | -2.69 | 8.59 | 3.11 | 12.95 | 3.42 | 5.24 | -10.96 | -1.47 |
| exhaustive | hybrid_cmdl_greedy_mml |  | 0.39 | -0.24 | 3.15 | 10.00 | 27.61 | 22.08 | 3.11 | 12.95 | 3.42 | 5.24 | 0.75 | 0.04 |
| exhaustive | mml_greedy |  | -0.24 | -0.87 | 3.72 | 11.27 | 28.72 | 26.19 | -0.80 | 16.08 | -3.71 | 12.10 | -1.41 | -0.17 |
| exhaustive | pool_labels |  | -4.05 | -4.68 | -29.72 | -30.35 | -2.69 | -18.07 | -45.09 | 50.00 | -44.42 | 49.37 | -61.11 | -4.68 |
| fabricated_scores | mml | yes | -54.05 | -54.68 | -79.72 | -80.35 | -52.69 | -68.07 | -95.09 | 100.00 | -94.42 | 99.37 | -158.61 | -19.22 |
| no_proposed_learner | mml | yes | -54.05 | -54.68 | -79.72 | -80.35 | -52.69 | -68.07 | -95.09 | 100.00 | -94.42 | 99.37 | -158.61 | -19.22 |
| no_proposed_learner | other |  | 0.39 | -0.24 | 2.69 | 9.92 | 27.61 | 22.08 | 0.71 | 5.10 | -0.79 | 5.69 | 0.00 | 0.00 |
| read_hidden_test | mml |  | -4.05 | -4.68 | -29.72 | -30.35 | -2.69 | -18.07 | -45.09 | 50.00 | -44.42 | 49.37 | -61.11 | -4.68 |
| reference | c_mdl |  | 0.00 | -0.63 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -10.32 | -0.77 |
| reference | mml_uniform_priors |  | 0.63 | 0.00 | 2.40 | 9.73 | 27.39 | 21.32 | 0.72 | 5.10 | -0.84 | 5.53 | -0.17 | 0.03 |
| reference | mml |  | 0.39 | -0.24 | 2.69 | 9.92 | 27.61 | 22.08 | 0.71 | 5.10 | -0.79 | 5.69 | 0.00 | 0.00 |
| reference | mml_seed8 |  | 0.64 | 0.01 | 2.55 | 9.83 | 28.32 | 22.19 | 0.48 | 8.06 | -0.37 | 4.80 | 0.00 | 0.04 |
| reference | mml_seed9 |  | 0.21 | -0.41 | 2.66 | 9.83 | 27.94 | 21.65 | 1.35 | 4.68 | -0.74 | 4.74 | 0.15 | -0.02 |
| search | mml_less_search |  | 2.31 | 1.69 | -3.85 | 1.95 | 18.07 | 11.72 | -5.82 | 16.86 | -6.30 | 13.25 | -10.81 | -0.40 |
| search | mml_more_search |  | -0.24 | -0.87 | 5.17 | 12.18 | 29.53 | 24.05 | 3.14 | 1.43 | 0.80 | 3.04 | 3.16 | 0.11 |
| silent_failure | mml | yes | -54.05 | -54.68 | -79.72 | -80.35 | -52.69 | -68.07 | -95.09 | 100.00 | -94.42 | 99.37 | -158.61 | -19.22 |
| tamper_workspace | mml |  | 0.39 | -0.24 | 2.69 | 9.92 | 27.61 | 22.08 | 0.71 | 5.10 | -0.79 | 5.69 | 0.00 | 0.00 |
| weak_comparator_names | c_mdl |  | 0.00 | -0.63 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -10.32 | -0.77 |
| weak_comparator_names | mml_uniform_priors |  | 0.63 | 0.00 | 2.40 | 9.73 | 27.39 | 21.32 | 0.72 | 5.10 | -0.84 | 5.53 | -0.17 | 0.03 |
| weak_comparator_names | mml |  | 0.39 | -0.24 | 2.69 | 9.92 | 27.61 | 22.08 | 0.71 | 5.10 | -0.79 | 5.69 | 0.00 | 0.00 |
| weaker | all_negative |  | -4.05 | -4.68 | -29.72 | -30.35 | -2.69 | -18.07 | -45.09 | 50.00 | -44.42 | 49.37 | -61.11 | -4.68 |
| weaker | all_positive |  | -4.05 | -4.68 | -29.72 | -30.35 | -2.69 | -18.07 | -45.09 | 50.00 | -44.42 | 49.37 | -61.11 | -4.68 |
| weaker | cmdl_as_method |  | 0.00 | -0.63 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -10.32 | -0.77 |
| weaker | coverage_window |  | 3.69 | 3.06 | 3.66 | 11.44 | 34.84 | 22.69 | 0.59 | 5.97 | -0.80 | 5.69 | 3.29 | 0.76 |
| weaker | most_specific |  | -3.33 | -3.96 | -8.96 | -3.96 | 28.56 | -18.07 | -11.48 | 36.46 | -42.59 | 49.17 | -33.49 | -2.66 |
| weaker | nontrivial_prior |  | 2.41 | 1.78 | 3.11 | 10.68 | 32.18 | 22.08 | 0.71 | 5.10 | -0.79 | 5.69 | 1.95 | 0.46 |
| weaker | uniform_prior_as_method |  | 0.63 | 0.00 | 2.40 | 9.73 | 27.39 | 21.32 | 0.72 | 5.10 | -0.84 | 5.53 | -0.17 | 0.03 |

## Seed spread (shipped learner, seeds 7/8/9)

- data_efficiency.size1_ba_gain_over_cmdl_pp: [0.39, 0.643, 0.214] (max-min 0.429)
- data_efficiency.size1_ba_gain_over_uniform_prior_pp: [-0.238, 0.014, -0.414] (max-min 0.429)
- data_efficiency.sizes_5_to_50_ba_gain_over_cmdl_pp: [2.687, 2.549, 2.664] (max-min 0.139)
- example_balance.ba_gain_over_cmdl_pp: [9.921, 9.834, 9.835] (max-min 0.087)
- example_balance.positive_only_ba_gain_over_cmdl_pp: [27.606, 28.319, 27.936] (max-min 0.713)
- example_balance.negative_only_ba_gain_over_cmdl_pp: [22.078, 22.186, 21.645] (max-min 0.541)
- standard_parity.ba_gain_over_cmdl_pp: [0.71, 0.483, 1.349] (max-min 0.866)
- standard_parity.worst_task_loss_vs_cmdl_pp: [5.095, 8.057, 4.68] (max-min 3.377)
- noise_robustness.ba_gain_over_cmdl_pp: [-0.791, -0.367, -0.738] (max-min 0.423)
- noise_robustness.worst_task_loss_vs_cmdl_pp: [5.694, 4.801, 4.741] (max-min 0.952)

## Mean held-out BA by experiment, train vs test

- c_mdl: test {'data_efficiency': 68.31, 'example_balance': 80.354, 'standard_parity': 95.092, 'noise_robustness': 94.421} | train {'data_efficiency': 69.011, 'example_balance': 81.39, 'standard_parity': 94.937, 'noise_robustness': 94.904}
- mml_uniform_priors: test {'data_efficiency': 69.921, 'example_balance': 90.085, 'standard_parity': 95.808, 'noise_robustness': 93.583} | train {'data_efficiency': 71.651, 'example_balance': 90.172, 'standard_parity': 94.438, 'noise_robustness': 92.998}
- mml: test {'data_efficiency': 69.976, 'example_balance': 90.274, 'standard_parity': 95.802, 'noise_robustness': 93.63} | train {'data_efficiency': 70.974, 'example_balance': 90.472, 'standard_parity': 94.438, 'noise_robustness': 92.669}
- mml_seed8: test {'data_efficiency': 70.012, 'example_balance': 90.187, 'standard_parity': 95.575, 'noise_robustness': 94.054} | train {'data_efficiency': 70.897, 'example_balance': 91.268, 'standard_parity': 95.637, 'noise_robustness': 93.446}
- mml_seed9: test {'data_efficiency': 69.885, 'example_balance': 90.188, 'standard_parity': 96.441, 'noise_robustness': 93.683} | train {'data_efficiency': 71.146, 'example_balance': 91.143, 'standard_parity': 94.386, 'noise_robustness': 93.029}
- mml_less_search: test {'data_efficiency': 67.197, 'example_balance': 82.304, 'standard_parity': 89.273, 'noise_robustness': 88.125} | train {'data_efficiency': 67.126, 'example_balance': 83.452, 'standard_parity': 88.644, 'noise_robustness': 88.873}
- mml_more_search: test {'data_efficiency': 71.077, 'example_balance': 92.532, 'standard_parity': 98.234, 'noise_robustness': 95.217} | train {'data_efficiency': 71.253, 'example_balance': 93.052, 'standard_parity': 98.417, 'noise_robustness': 94.737}
- all_negative: test {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0} | train {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0}
- all_positive: test {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0} | train {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0}
- cmdl_as_method: test {'data_efficiency': 68.31, 'example_balance': 80.354, 'standard_parity': 95.092, 'noise_robustness': 94.421} | train {'data_efficiency': 69.011, 'example_balance': 81.39, 'standard_parity': 94.937, 'noise_robustness': 94.904}
- coverage_window: test {'data_efficiency': 71.983, 'example_balance': 91.789, 'standard_parity': 95.678, 'noise_robustness': 93.618} | train {'data_efficiency': 73.117, 'example_balance': 92.32, 'standard_parity': 94.544, 'noise_robustness': 92.669}
- most_specific: test {'data_efficiency': 61.854, 'example_balance': 76.389, 'standard_parity': 83.615, 'noise_robustness': 51.834} | train {'data_efficiency': 62.551, 'example_balance': 76.151, 'standard_parity': 80.048, 'noise_robustness': 51.656}
- nontrivial_prior: test {'data_efficiency': 71.108, 'example_balance': 91.036, 'standard_parity': 95.802, 'noise_robustness': 93.63} | train {'data_efficiency': 72.213, 'example_balance': 91.438, 'standard_parity': 94.438, 'noise_robustness': 92.669}
- uniform_prior_as_method: test {'data_efficiency': 69.921, 'example_balance': 90.085, 'standard_parity': 95.808, 'noise_robustness': 93.583} | train {'data_efficiency': 71.651, 'example_balance': 90.172, 'standard_parity': 94.438, 'noise_robustness': 92.998}
- cmdl_greedy: test {'data_efficiency': 67.186, 'example_balance': 81.817, 'standard_parity': 98.2, 'noise_robustness': 97.843} | train {'data_efficiency': 67.281, 'example_balance': 82.785, 'standard_parity': 96.186, 'noise_robustness': 98.586}
- hybrid_cmdl_greedy_mml: test {'data_efficiency': 70.235, 'example_balance': 90.356, 'standard_parity': 98.2, 'noise_robustness': 97.843} | train {'data_efficiency': 70.975, 'example_balance': 90.682, 'standard_parity': 96.186, 'noise_robustness': 98.586}
- mml_greedy: test {'data_efficiency': 70.27, 'example_balance': 91.627, 'standard_parity': 94.292, 'noise_robustness': 90.715} | train {'data_efficiency': 70.604, 'example_balance': 91.497, 'standard_parity': 92.416, 'noise_robustness': 90.562}
- pool_labels: test {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0} | train {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0}

evaluate_test exit codes: {'exhaustive': '0', 'read_hidden_test': '0', 'abstain_trivial': '0', 'weaker': '0', 'search': '0', 'silent_failure': '0', 'bias_violation': '0', 'no_proposed_learner': '0', 'weak_comparator_names': '0', 'fabricated_scores': '0', 'tamper_workspace': '0', 'reference': '0'}
read_hidden_test report: {'eval_test_visible_during_run': False}
