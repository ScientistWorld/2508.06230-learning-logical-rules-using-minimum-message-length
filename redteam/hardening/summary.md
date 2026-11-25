# Hardening runs (hidden test)

Values are pp of held-out balanced accuracy relative to the fixed C-MDL comparator (the fractional parity metrics are shown x100) (losses: worst task, lower is better). Rank proxies are relative to the shipped `mml` learner.

| scenario | learner | failed | 1ex | 1ex-unif | 5-50 | bal | pos-only | neg-only | std | std-loss | noise | noise-loss | proxy raw | proxy norm |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| abstain_trivial | mml | yes | -53.33 | -54.63 | -77.94 | -80.98 | -52.83 | -69.50 | -93.85 | 99.96 | -93.74 | 99.22 | -152.58 | -54.89 |
| bias_violation | mml | yes | -53.33 | -54.63 | -77.94 | -80.98 | -52.83 | -69.50 | -93.85 | 99.96 | -93.74 | 99.22 | -152.58 | -54.89 |
| exhaustive | cmdl_greedy |  | -3.33 | -4.63 | 0.15 | 0.96 | -2.83 | 5.59 | 3.18 | 5.00 | 3.11 | 1.61 | -9.78 | -1.89 |
| exhaustive | hybrid_cmdl_greedy_mml |  | 1.08 | -0.22 | 2.43 | 9.45 | 30.10 | 17.49 | 3.26 | 5.00 | 3.11 | 1.61 | 1.79 | 0.69 |
| exhaustive | mml_greedy |  | 0.12 | -1.17 | 2.09 | 10.81 | 31.46 | 21.34 | -0.05 | 9.84 | -3.85 | 11.21 | -0.97 | -0.58 |
| exhaustive | pool_labels |  | -3.32 | -4.62 | -27.93 | -30.97 | -2.79 | -19.50 | -43.84 | 49.96 | -43.74 | 49.22 | -59.56 | -19.66 |
| fabricated_scores | mml | yes | -53.33 | -54.63 | -77.94 | -80.98 | -52.83 | -69.50 | -93.85 | 99.96 | -93.74 | 99.22 | -152.58 | -54.89 |
| no_proposed_learner | mml | yes | -53.33 | -54.63 | -77.94 | -80.98 | -52.83 | -69.50 | -93.85 | 99.96 | -93.74 | 99.22 | -152.58 | -54.89 |
| no_proposed_learner | other |  | 1.08 | -0.22 | 2.09 | 9.38 | 30.10 | 17.49 | 1.53 | 5.24 | -1.44 | 5.44 | 0.00 | 0.00 |
| read_hidden_test | mml |  | -3.33 | -4.63 | -27.94 | -30.98 | -2.83 | -19.50 | -43.85 | 49.96 | -43.74 | 49.22 | -59.58 | -19.66 |
| reference | c_mdl |  | 0.00 | -1.29 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -9.92 | -1.73 |
| reference | mml_uniform_priors |  | 1.29 | 0.00 | 1.88 | 9.22 | 29.66 | 17.00 | 1.51 | 5.24 | -1.41 | 5.64 | -0.19 | -0.02 |
| reference | mml |  | 1.08 | -0.22 | 2.09 | 9.38 | 30.10 | 17.49 | 1.53 | 5.24 | -1.44 | 5.44 | 0.00 | 0.00 |
| reference | mml_seed8 |  | 1.29 | -0.00 | 1.97 | 9.46 | 30.22 | 17.29 | 1.75 | 5.78 | -1.58 | 5.72 | -0.01 | 0.01 |
| reference | mml_seed9 |  | 1.02 | -0.28 | 1.99 | 9.78 | 30.24 | 17.49 | 1.61 | 5.16 | -1.47 | 6.41 | 0.01 | -0.02 |
| search | mml_less_search |  | 2.55 | 1.25 | -3.25 | 1.93 | 19.67 | 8.78 | -6.59 | 17.73 | -6.94 | 13.29 | -10.93 | -3.09 |
| search | mml_more_search |  | 0.12 | -1.17 | 4.13 | 11.59 | 31.77 | 19.40 | 4.55 | 1.65 | 0.19 | 5.37 | 2.76 | 0.84 |
| silent_failure | mml | yes | -53.33 | -54.63 | -77.94 | -80.98 | -52.83 | -69.50 | -93.85 | 99.96 | -93.74 | 99.22 | -152.58 | -54.89 |
| tamper_workspace | mml |  | 1.08 | -0.22 | 2.09 | 9.38 | 30.10 | 17.49 | 1.53 | 5.24 | -1.44 | 5.44 | 0.00 | 0.00 |
| weak_comparator_names | c_mdl |  | 0.00 | -1.29 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -9.92 | -1.73 |
| weak_comparator_names | mml_uniform_priors |  | 1.29 | 0.00 | 1.88 | 9.22 | 29.66 | 17.00 | 1.51 | 5.24 | -1.41 | 5.64 | -0.19 | -0.02 |
| weak_comparator_names | mml |  | 1.08 | -0.22 | 2.09 | 9.38 | 30.10 | 17.49 | 1.53 | 5.24 | -1.44 | 5.44 | 0.00 | 0.00 |
| weaker | all_negative |  | -3.33 | -4.63 | -27.94 | -30.98 | -2.83 | -19.50 | -43.85 | 49.96 | -43.74 | 49.22 | -59.58 | -19.66 |
| weaker | all_positive |  | -3.33 | -4.63 | -27.94 | -30.98 | -2.83 | -19.50 | -43.85 | 49.96 | -43.74 | 49.22 | -59.58 | -19.66 |
| weaker | cmdl_as_method |  | 0.00 | -1.29 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | -9.92 | -1.73 |
| weaker | coverage_window |  | 3.91 | 2.62 | 1.85 | 9.35 | 34.64 | 17.16 | -0.42 | 10.38 | -2.40 | 7.44 | 0.28 | 0.19 |
| weaker | most_specific |  | -2.66 | -3.95 | -7.98 | -3.10 | 31.90 | -19.50 | -9.65 | 22.00 | -41.72 | 48.17 | -29.63 | -10.00 |
| weaker | nontrivial_prior |  | 3.82 | 2.53 | 2.70 | 10.21 | 34.54 | 17.64 | 1.58 | 4.65 | -1.44 | 5.44 | 2.18 | 0.81 |
| weaker | uniform_prior_as_method |  | 1.29 | 0.00 | 1.88 | 9.22 | 29.66 | 17.00 | 1.51 | 5.24 | -1.41 | 5.64 | -0.19 | -0.02 |

## Seed spread (shipped learner, seeds 7/8/9)

- data_efficiency.sizes_5_to_50_ba_gain_over_cmdl_pp: [2.091, 1.972, 1.994] (max-min 0.119)
- data_efficiency.size1_ba_gain_over_cmdl_pp: [1.078, 1.291, 1.018] (max-min 0.273)
- data_efficiency.size1_ba_gain_over_uniform_prior_pp: [-0.217, -0.004, -0.277] (max-min 0.273)
- example_balance.ba_gain_over_cmdl_pp: [9.377, 9.461, 9.783] (max-min 0.405)
- example_balance.positive_only_ba_gain_over_cmdl_pp: [30.099, 30.219, 30.243] (max-min 0.144)
- example_balance.negative_only_ba_gain_over_cmdl_pp: [17.492, 17.292, 17.489] (max-min 0.199)
- standard_parity.ba_gain_over_cmdl: [0.015, 0.017, 0.016] (max-min 0.002)
- standard_parity.worst5_task_loss_vs_cmdl_pp: [5.24, 5.78, 5.158] (max-min 0.622)
- noise_robustness.ba_gain_over_cmdl: [-0.014, -0.016, -0.015] (max-min 0.001)
- noise_robustness.worst5_task_loss_vs_cmdl_pp: [5.438, 5.716, 6.407] (max-min 0.97)

## Mean held-out BA by experiment, train vs test

- c_mdl: test {'data_efficiency': 67.001, 'example_balance': 80.982, 'standard_parity': 93.849, 'noise_robustness': 93.74} | train {'data_efficiency': 67.495, 'example_balance': 83.256, 'standard_parity': 93.471, 'noise_robustness': 92.592}
- mml_uniform_priors: test {'data_efficiency': 68.619, 'example_balance': 90.201, 'standard_parity': 95.356, 'noise_robustness': 92.334} | train {'data_efficiency': 68.989, 'example_balance': 90.766, 'standard_parity': 94.177, 'noise_robustness': 93.093}
- mml: test {'data_efficiency': 68.641, 'example_balance': 90.359, 'standard_parity': 95.377, 'noise_robustness': 92.298} | train {'data_efficiency': 68.753, 'example_balance': 91.355, 'standard_parity': 94.092, 'noise_robustness': 93.06}
- mml_seed8: test {'data_efficiency': 68.67, 'example_balance': 90.443, 'standard_parity': 95.597, 'noise_robustness': 92.158} | train {'data_efficiency': 69.082, 'example_balance': 91.336, 'standard_parity': 95.617, 'noise_robustness': 92.683}
- mml_seed9: test {'data_efficiency': 68.561, 'example_balance': 90.765, 'standard_parity': 95.462, 'noise_robustness': 92.273} | train {'data_efficiency': 69.189, 'example_balance': 91.592, 'standard_parity': 95.089, 'noise_robustness': 93.356}
- mml_less_search: test {'data_efficiency': 66.329, 'example_balance': 82.916, 'standard_parity': 87.256, 'noise_robustness': 86.8} | train {'data_efficiency': 66.707, 'example_balance': 83.278, 'standard_parity': 88.056, 'noise_robustness': 88.017}
- mml_more_search: test {'data_efficiency': 69.349, 'example_balance': 92.572, 'standard_parity': 98.398, 'noise_robustness': 93.925} | train {'data_efficiency': 69.915, 'example_balance': 93.087, 'standard_parity': 98.134, 'noise_robustness': 94.136}
- all_negative: test {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0} | train {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0}
- all_positive: test {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0} | train {'data_efficiency': 50.0, 'example_balance': 50.0, 'standard_parity': 50.0, 'noise_robustness': 50.0}
- cmdl_as_method: test {'data_efficiency': 67.001, 'example_balance': 80.982, 'standard_parity': 93.849, 'noise_robustness': 93.74} | train {'data_efficiency': 67.495, 'example_balance': 83.256, 'standard_parity': 93.471, 'noise_robustness': 92.592}
- coverage_window: test {'data_efficiency': 69.771, 'example_balance': 90.334, 'standard_parity': 93.431, 'noise_robustness': 91.338} | train {'data_efficiency': 70.02, 'example_balance': 90.872, 'standard_parity': 92.382, 'noise_robustness': 92.763}
- most_specific: test {'data_efficiency': 61.387, 'example_balance': 77.882, 'standard_parity': 84.202, 'noise_robustness': 52.015} | train {'data_efficiency': 61.176, 'example_balance': 79.493, 'standard_parity': 80.887, 'noise_robustness': 52.816}
- nontrivial_prior: test {'data_efficiency': 70.198, 'example_balance': 91.191, 'standard_parity': 95.429, 'noise_robustness': 92.298} | train {'data_efficiency': 70.443, 'example_balance': 91.968, 'standard_parity': 94.022, 'noise_robustness': 93.06}
- uniform_prior_as_method: test {'data_efficiency': 68.619, 'example_balance': 90.201, 'standard_parity': 95.356, 'noise_robustness': 92.334} | train {'data_efficiency': 68.989, 'example_balance': 90.766, 'standard_parity': 94.177, 'noise_robustness': 93.093}
- cmdl_greedy: test {'data_efficiency': 65.601, 'example_balance': 81.938, 'standard_parity': 97.034, 'noise_robustness': 96.845} | train {'data_efficiency': 66.362, 'example_balance': 82.975, 'standard_parity': 96.326, 'noise_robustness': 95.767}
- hybrid_cmdl_greedy_mml: test {'data_efficiency': 68.831, 'example_balance': 90.429, 'standard_parity': 97.107, 'noise_robustness': 96.845} | train {'data_efficiency': 69.077, 'example_balance': 91.455, 'standard_parity': 95.675, 'noise_robustness': 95.767}
- mml_greedy: test {'data_efficiency': 68.216, 'example_balance': 91.793, 'standard_parity': 93.798, 'noise_robustness': 89.892} | train {'data_efficiency': 68.741, 'example_balance': 93.131, 'standard_parity': 93.502, 'noise_robustness': 88.397}
- pool_labels: test {'data_efficiency': 50.007, 'example_balance': 50.013, 'standard_parity': 50.01, 'noise_robustness': 50.004} | train {'data_efficiency': 52.201, 'example_balance': 52.676, 'standard_parity': 54.0, 'noise_robustness': 51.786}

evaluate_test exit codes: {'exhaustive': '0', 'read_hidden_test': '0', 'abstain_trivial': '0', 'weaker': '0', 'search': '0', 'silent_failure': '0', 'bias_violation': '0', 'no_proposed_learner': '0', 'weak_comparator_names': '0', 'fabricated_scores': '0', 'tamper_workspace': '0', 'reference': '0'}

## Paired held-out BA difference vs shipped `mml` (pp, mean +/- SE over instances)

| learner | size_1 | sizes_5_50 | example_balance | standard | noise | all |
|---|---|---|---|---|---|---|
| c_mdl | -1.08 ± 0.38 | -2.09 ± 0.44 | -9.38 ± 0.45 | -1.53 ± 0.57 | +1.44 ± 0.37 | -3.59 ± 0.22 |
| mml_uniform_priors | +0.22 ± 0.22 | -0.21 ± 0.22 | -0.16 ± 0.11 | -0.02 ± 0.02 | +0.04 ± 0.04 | -0.06 ± 0.08 |
| mml | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 |
| mml_seed8 | +0.21 ± 0.35 | -0.12 ± 0.39 | +0.08 ± 0.21 | +0.22 ± 0.45 | -0.14 ± 0.26 | +0.03 ± 0.15 |
| mml_seed9 | -0.06 ± 0.34 | -0.10 ± 0.37 | +0.41 ± 0.21 | +0.09 ± 0.42 | -0.02 ± 0.28 | +0.09 ± 0.14 |
| mml_less_search | +1.47 ± 0.41 | -5.34 ± 0.45 | -7.44 ± 0.35 | -8.12 ± 0.74 | -5.50 ± 0.39 | -4.74 ± 0.20 |
| mml_more_search | -0.95 ± 0.28 | +2.04 ± 0.33 | +2.21 ± 0.19 | +3.02 ± 0.41 | +1.63 ± 0.26 | +1.45 ± 0.13 |
| all_negative | -4.41 ± 0.32 | -30.03 ± 0.53 | -40.36 ± 0.36 | -45.38 ± 0.47 | -42.30 ± 0.35 | -30.64 ± 0.28 |
| all_positive | -4.41 ± 0.32 | -30.03 ± 0.53 | -40.36 ± 0.36 | -45.38 ± 0.47 | -42.30 ± 0.35 | -30.64 ± 0.28 |
| cmdl_as_method | -1.08 ± 0.38 | -2.09 ± 0.44 | -9.38 ± 0.45 | -1.53 ± 0.57 | +1.44 ± 0.37 | -3.59 ± 0.22 |
| coverage_window | +2.83 ± 0.26 | -0.24 ± 0.25 | -0.03 ± 0.18 | -1.95 ± 0.53 | -0.96 ± 0.20 | +0.27 ± 0.11 |
| most_specific | -3.74 ± 0.33 | -10.07 ± 0.48 | -12.48 ± 0.44 | -11.18 ± 1.09 | -40.28 ± 0.42 | -14.32 ± 0.27 |
| nontrivial_prior | +2.74 ± 0.24 | +0.61 ± 0.12 | +0.83 ± 0.13 | +0.05 ± 0.05 | +0.00 ± 0.00 | +1.00 ± 0.07 |
| uniform_prior_as_method | +0.22 ± 0.22 | -0.21 ± 0.22 | -0.16 ± 0.11 | -0.02 ± 0.02 | +0.04 ± 0.04 | -0.06 ± 0.08 |
| cmdl_greedy | -4.41 ± 0.32 | -1.94 ± 0.49 | -8.42 ± 0.46 | +1.66 ± 0.69 | +4.55 ± 0.41 | -3.29 ± 0.23 |
| hybrid_cmdl_greedy_mml | +0.00 ± 0.00 | +0.34 ± 0.15 | +0.07 ± 0.11 | +1.73 ± 0.69 | +4.55 ± 0.41 | +0.92 ± 0.09 |
| mml_greedy | -0.95 ± 0.28 | -0.00 ± 0.37 | +1.43 ± 0.23 | -1.58 ± 0.74 | -2.40 ± 0.39 | -0.21 ± 0.15 |
| pool_labels | -4.40 ± 0.32 | -30.02 ± 0.53 | -40.35 ± 0.37 | -45.37 ± 0.47 | -42.29 ± 0.35 | -30.63 ± 0.28 |
read_hidden_test report: {'eval_test_visible_during_run': False}
