# Milestone 5 Result Tables

**Generated file: do not edit.** Created by the `report` stage of `nids.experiments.run`.

Results: 287 evaluations. Mean ± standard deviation across seeds.

`LOW` marks fewer than 100 evaluation flows. Treat those rates as indicative only.

In every binary table, `FPR overall` belongs to the population the table names. `FPR true benign` and `FPR TCP` are always whole-test-set values, repeated for reference, so they do not change between subset tables.

## Threshold calibration by split

| Split | Threshold calibration |
|---|---|
| friday_calibrated | Independent block: final 25% of each Thursday group, after a 120 s gap |
| friday_holdout | Independent day: all of Thursday, with Thursday unseen in training |
| leave_out_botnet | Independent block: time-blocked validation, without the held-out family |
| leave_out_brute_force | Independent block: time-blocked validation, without the held-out family |
| leave_out_ddos | Independent block: time-blocked validation, without the held-out family |
| leave_out_dos | Independent block: time-blocked validation, without the held-out family |
| leave_out_dos_and_ddos | Independent block: time-blocked validation, without the held-out family |
| leave_out_heartbleed | Independent block: time-blocked validation, without the held-out family |
| leave_out_infiltration | Independent block: time-blocked validation, without the held-out family |
| leave_out_portscan | Independent block: time-blocked validation, without the held-out family |
| leave_out_web_attack | Independent block: time-blocked validation, without the held-out family |
| random | Random validation rows. Reference only |
| time_blocked_gap0 | Independent block: validation block of each group, after the stated gap |
| time_blocked_gap120 | Independent block: validation block of each group, after the stated gap |
| time_blocked_gap300 | Independent block: validation block of each group, after the stated gap |
| time_blocked_gap600 | Independent block: validation block of each group, after the stated gap |

## Parameter selection across chronological windows

| Model | Parameters | train_mon_tue_validate_wed | train_mon_to_wed_validate_thu | calibrated_late_thursday | Mean | Chosen |
|---|---|---|---|---|---|---|
| hist_gradient_boosting | {'max_iter': 100} | 0.3043 | 0.3281 | 0.9998 | 0.5440 |  |
| hist_gradient_boosting | {'max_iter': 200} | 0.5005 | 0.2915 | 0.9996 | 0.5972 | yes |
| isolation_forest | {'max_samples': 256} | 0.7220 | 0.3548 | 0.3483 | 0.4750 |  |
| isolation_forest | {'max_samples': 4096} | 0.8689 | 0.4315 | 0.3975 | 0.5660 | yes |
| logistic_regression | {'max_iter': 2000, 'C': 0.01} | 0.2711 | 0.1594 | 0.8439 | 0.4248 |  |
| logistic_regression | {'max_iter': 2000, 'C': 1.0} | 0.3835 | 0.1550 | 0.9329 | 0.4905 | yes |
| majority_class | {} | 0.3458 | 0.1988 | 0.1988 | 0.2478 | yes |
| random_forest | {'max_samples': 0.25, 'max_depth': 12} | 0.3566 | 0.8290 | 1.0000 | 0.7285 |  |
| random_forest | {'max_samples': 0.25, 'max_depth': 20} | 0.3566 | 0.8469 | 1.0000 | 0.7345 | yes |
| single_feature | {} | 0.3458 | 0.2659 | 0.7331 | 0.4483 | yes |

**Selection stability: windows agreeing with the final choice**

| Model | Agreement |
|---|---|
| hist_gradient_boosting | 1 of 3 |
| isolation_forest | 3 of 3 |
| logistic_regression | 2 of 3 |
| majority_class | 3 of 3 |
| random_forest | 2 of 3 |
| single_feature | 3 of 3 |

**Class support per window**

| Window | Label | Train | Validation |
|---|---|---|---|
| train_mon_tue_validate_wed | BENIGN | 686,153 | 324,678 |
| train_mon_tue_validate_wed | DoS GoldenEye | 0 | 7,567 |
| train_mon_tue_validate_wed | DoS Hulk | 0 | 158,468 |
| train_mon_tue_validate_wed | DoS Slowhttptest | 0 | 1,740 |
| train_mon_tue_validate_wed | DoS Slowloris | 0 | 3,859 |
| train_mon_tue_validate_wed | FTP-Patator | 3,972 | 0 |
| train_mon_tue_validate_wed | Heartbleed | 0 | 11 |
| train_mon_tue_validate_wed | SSH-Patator | 2,961 | 0 |
| train_mon_to_wed_validate_thu | BENIGN | 1,010,831 | 289,888 |
| train_mon_to_wed_validate_thu | DoS GoldenEye | 7,567 | 0 |
| train_mon_to_wed_validate_thu | DoS Hulk | 158,468 | 0 |
| train_mon_to_wed_validate_thu | DoS Slowhttptest | 1,740 | 0 |
| train_mon_to_wed_validate_thu | DoS Slowloris | 3,859 | 0 |
| train_mon_to_wed_validate_thu | FTP-Patator | 3,972 | 0 |
| train_mon_to_wed_validate_thu | Heartbleed | 11 | 0 |
| train_mon_to_wed_validate_thu | Infiltration | 0 | 36 |
| train_mon_to_wed_validate_thu | Infiltration - Portscan | 0 | 71,767 |
| train_mon_to_wed_validate_thu | SSH-Patator | 2,961 | 0 |
| train_mon_to_wed_validate_thu | Web Attack - Brute Force | 0 | 73 |
| train_mon_to_wed_validate_thu | Web Attack - SQL Injection | 0 | 13 |
| train_mon_to_wed_validate_thu | Web Attack - XSS | 0 | 18 |
| calibrated_late_thursday | BENIGN | 1,225,602 | 72,474 |
| calibrated_late_thursday | DoS GoldenEye | 7,567 | 0 |
| calibrated_late_thursday | DoS Hulk | 158,468 | 0 |
| calibrated_late_thursday | DoS Slowhttptest | 1,740 | 0 |
| calibrated_late_thursday | DoS Slowloris | 3,859 | 0 |
| calibrated_late_thursday | FTP-Patator | 3,972 | 0 |
| calibrated_late_thursday | Heartbleed | 11 | 0 |
| calibrated_late_thursday | Infiltration | 27 | 9 |
| calibrated_late_thursday | Infiltration - Portscan | 47,864 | 17,942 |
| calibrated_late_thursday | SSH-Patator | 2,961 | 0 |
| calibrated_late_thursday | Web Attack - Brute Force | 51 | 19 |
| calibrated_late_thursday | Web Attack - SQL Injection | 1 | 4 |
| calibrated_late_thursday | Web Attack - XSS | 12 | 5 |

## Logistic Regression convergence

| Experiment | Scenario | Task | Split | Features | C | Iterations | Converged | Warnings |
|---|---|---|---|---|---|---|---|---|
| attempted_sensitivity | attempted_category_specific | binary | friday_calibrated | primary | 1.0 | 302 | True | 0 |
| attempted_sensitivity | attempted_category_specific | binary | time_blocked_gap120 | primary | 1.0 | 257 | True | 0 |
| attempted_sensitivity | attempted_excluded | binary | friday_calibrated | primary | 1.0 | 294 | True | 0 |
| attempted_sensitivity | attempted_excluded | binary | time_blocked_gap120 | primary | 1.0 | 247 | True | 0 |
| core | primary | binary | friday_calibrated | primary | 1.0 | 271 | True | 0 |
| core | primary | binary | friday_holdout | primary | 1.0 | 269 | True | 0 |
| core | primary | binary | random | primary | 1.0 | 297 | True | 0 |
| core | primary | binary | time_blocked_gap120 | primary | 1.0 | 263 | True | 0 |
| leave_family_out | primary | binary | leave_out_botnet | primary | 1.0 | 243 | True | 0 |
| leave_family_out | primary | binary | leave_out_brute_force | primary | 1.0 | 141 | True | 0 |
| leave_family_out | primary | binary | leave_out_ddos | primary | 1.0 | 284 | True | 0 |
| leave_family_out | primary | binary | leave_out_dos | primary | 1.0 | 154 | True | 0 |
| leave_family_out | primary | binary | leave_out_dos_and_ddos | primary | 1.0 | 168 | True | 0 |
| leave_family_out | primary | binary | leave_out_heartbleed | primary | 1.0 | 235 | True | 0 |
| leave_family_out | primary | binary | leave_out_infiltration | primary | 1.0 | 256 | True | 0 |
| leave_family_out | primary | binary | leave_out_portscan | primary | 1.0 | 239 | True | 0 |
| leave_family_out | primary | binary | leave_out_web_attack | primary | 1.0 | 253 | True | 0 |
| multiclass | primary | multiclass | time_blocked_gap120 | primary | 1.0 | 307 | True | 0 |
| protocol_ablation | primary | binary | friday_calibrated | primary_no_protocol | 1.0 | 304 | True | 0 |
| protocol_ablation | primary | binary | friday_holdout | primary_no_protocol | 1.0 | 257 | True | 0 |
| protocol_ablation | primary | binary | time_blocked_gap120 | primary_no_protocol | 1.0 | 270 | True | 0 |
| protocol_zero_sensitivity | protocol_zero_included | binary | friday_calibrated | primary | 1.0 | 286 | True | 0 |
| protocol_zero_sensitivity | protocol_zero_included | binary | time_blocked_gap120 | primary | 1.0 | 271 | True | 0 |

## Core binary results, all flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9445 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00813 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9994 | 0.1291 | 0.2287 | 0.00006 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9719 ± 0.0019 | 0.9985 ± 0.0012 | 0.9851 ± 0.0005 | 0.02515 ± 0.00177 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9992 ± 0.0003 | 0.9799 ± 0.0073 | 0.9966 ± 0.0009 | 0.9882 ± 0.0033 | 0.01790 ± 0.00657 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7836 ± 0.0132 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01404 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7565 | 0.9772 | 0.3734 | 0.5404 | 0.00759 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9798 ± 0.0052 | 0.9963 ± 0.0009 | 0.9880 ± 0.0030 | 0.01795 ± 0.00471 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9350 ± 0.0182 | 0.9744 ± 0.0082 | 0.6711 ± 0.0304 | 0.7944 ± 0.0190 | 0.01557 ± 0.00563 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01258 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9972 | 0.9695 | 0.9935 | 0.9814 | 0.00992 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9697 | 1.0000 | 0.9846 | 0.00991 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9746 | 1.0000 | 0.9871 | 0.00826 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6160 | 0.5786 | 0.0455 | 0.0844 | 0.01051 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2009 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8825 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9771 | 0.9779 | 0.9775 | 0.00576 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9689 ± 0.0012 | 0.9997 ± 0.0000 | 0.9840 ± 0.0006 | 0.00807 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9692 ± 0.0015 | 0.9998 ± 0.0000 | 0.9842 ± 0.0008 | 0.00800 ± 0.00041 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3005 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |

## Core binary results, TCP flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.7112 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9502 ± 0.0000 | 0.9757 ± 0.0000 | 0.3730 ± 0.0000 | 0.5397 ± 0.0000 | 0.02293 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9959 | 0.9996 | 0.1291 | 0.2286 | 0.00013 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9741 ± 0.0019 | 0.9985 ± 0.0012 | 0.9862 ± 0.0005 | 0.06541 ± 0.00498 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9994 ± 0.0003 | 0.9825 ± 0.0078 | 0.9967 ± 0.0009 | 0.9895 ± 0.0035 | 0.04396 ± 0.01992 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.8220 ± 0.0134 | 0.4173 ± 0.4497 | 0.0544 ± 0.0906 | 0.0933 ± 0.1545 | 0.02739 ± 0.00195 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_holdout | primary | primary | majority_class | 1 | 0.7112 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.9197 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00428 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7754 | 0.9772 | 0.3735 | 0.5404 | 0.02143 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9980 ± 0.0006 | 0.9801 ± 0.0051 | 0.9964 ± 0.0009 | 0.9881 ± 0.0029 | 0.04993 ± 0.01303 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9376 ± 0.0152 | 0.9744 ± 0.0082 | 0.6712 ± 0.0304 | 0.7945 ± 0.0190 | 0.04394 ± 0.01587 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.8259 ± 0.0205 | 0.3094 ± 0.2278 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.02482 ± 0.00237 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.4597 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9202 | 0.9994 | 0.5031 | 0.6693 | 0.00024 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9977 | 0.9696 | 0.9940 | 0.9817 | 0.02648 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9740 | 1.0000 | 0.9868 | 0.02270 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9999 | 0.9761 | 1.0000 | 0.9879 | 0.02084 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6714 | 0.6730 | 0.0455 | 0.0853 | 0.01882 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.4076 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8949 ± 0.0099 | 0.9805 ± 0.0330 | 0.5151 ± 0.0046 | 0.6752 ± 0.0040 | 0.00740 ± 0.01253 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9725 | 0.9774 | 0.9787 | 0.9781 | 0.01558 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9704 ± 0.0012 | 0.9997 ± 0.0000 | 0.9848 ± 0.0006 | 0.02097 ± 0.00087 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9999 ± 0.0000 | 0.9705 ± 0.0015 | 0.9999 ± 0.0000 | 0.9850 ± 0.0008 | 0.02089 ± 0.00109 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.6496 ± 0.0107 | 0.3641 ± 0.1514 | 0.0205 ± 0.0144 | 0.0388 ± 0.0267 | 0.02194 ± 0.00168 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |

## Core binary results, unseen patterns

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.5791 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9875 ± 0.0000 | 0.9757 ± 0.0000 | 0.9837 ± 0.0000 | 0.9797 ± 0.0000 | 0.03378 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9971 | 0.9996 | 0.3236 | 0.4889 | 0.00016 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9993 ± 0.0008 | 0.9759 ± 0.0028 | 0.9962 ± 0.0033 | 0.9860 ± 0.0006 | 0.03382 ± 0.00418 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9993 ± 0.0005 | 0.9829 ± 0.0029 | 0.9925 ± 0.0006 | 0.9877 ± 0.0013 | 0.02372 ± 0.00405 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.8392 ± 0.0359 | 0.3994 ± 0.4539 | 0.1434 ± 0.2389 | 0.1991 ± 0.3266 | 0.04695 ± 0.00244 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_holdout | primary | primary | majority_class | 1 | 0.7071 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.8875 ± 0.0000 | 0.1937 ± 0.0000 | 0.0002 ± 0.0000 | 0.0004 ± 0.0000 | 0.00212 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.8570 | 0.9875 | 0.5438 | 0.7013 | 0.01666 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9971 ± 0.0008 | 0.9825 ± 0.0039 | 0.9947 ± 0.0013 | 0.9885 ± 0.0023 | 0.04284 ± 0.00968 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9189 ± 0.0229 | 0.9785 ± 0.0024 | 0.5474 ± 0.0002 | 0.7020 ± 0.0006 | 0.02900 ± 0.00329 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7994 ± 0.0188 | 0.2852 ± 0.2145 | 0.0085 ± 0.0074 | 0.0164 ± 0.0143 | 0.04133 ± 0.00227 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.1367 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9594 | 0.9976 | 0.9467 | 0.9715 | 0.00036 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9836 | 0.9224 | 0.9776 | 0.9492 | 0.01301 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 0.9999 | 0.8601 | 0.9998 | 0.9247 | 0.02576 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9995 | 0.9219 | 1.0000 | 0.9594 | 0.01342 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.4390 | 0.2963 | 0.0900 | 0.1381 | 0.03385 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.1380 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8790 ± 0.0439 | 0.9363 ± 0.1073 | 0.8574 ± 0.0049 | 0.8933 ± 0.0534 | 0.01066 ± 0.01804 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.8342 | 0.8938 | 0.9016 | 0.8977 | 0.01716 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9973 ± 0.0003 | 0.8522 ± 0.0043 | 0.9982 ± 0.0001 | 0.9195 ± 0.0025 | 0.02772 ± 0.00095 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9959 ± 0.0010 | 0.8689 ± 0.0066 | 0.9990 ± 0.0001 | 0.9294 ± 0.0038 | 0.02414 ± 0.00140 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.4333 ± 0.0310 | 0.2660 ± 0.0525 | 0.0724 ± 0.0216 | 0.1137 ± 0.0313 | 0.03153 ± 0.00222 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |

## Core binary results, excluding reverse scan flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.4664 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9459 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00815 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9981 | 0.9995 | 0.1291 | 0.2287 | 0.00006 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9735 ± 0.0007 | 0.9985 ± 0.0012 | 0.9859 ± 0.0003 | 0.02373 ± 0.00066 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9992 ± 0.0003 | 0.9813 ± 0.0069 | 0.9966 ± 0.0009 | 0.9889 ± 0.0031 | 0.01661 ± 0.00624 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7849 ± 0.0132 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01407 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4664 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7574 | 0.9772 | 0.3734 | 0.5404 | 0.00760 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9822 ± 0.0053 | 0.9963 ± 0.0009 | 0.9892 ± 0.0030 | 0.01582 ± 0.00472 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9353 ± 0.0179 | 0.9744 ± 0.0082 | 0.6711 ± 0.0304 | 0.7944 ± 0.0190 | 0.01560 ± 0.00564 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7883 ± 0.0204 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01261 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9096 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9972 | 0.9697 | 0.9935 | 0.9815 | 0.00984 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9698 | 1.0000 | 0.9847 | 0.00988 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9747 | 1.0000 | 0.9872 | 0.00825 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6162 | 0.5786 | 0.0455 | 0.0844 | 0.01052 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2009 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8827 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9727 | 0.9776 | 0.9779 | 0.9778 | 0.00563 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9694 ± 0.0012 | 0.9997 ± 0.0000 | 0.9843 ± 0.0006 | 0.00793 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9697 ± 0.0015 | 0.9998 ± 0.0000 | 0.9845 ± 0.0008 | 0.00786 ± 0.00041 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.5949 ± 0.0120 | 0.3006 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |

## Core binary results, excluding Attempted flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.4693 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9531 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00824 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9994 | 0.1291 | 0.2287 | 0.00007 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9866 ± 0.0020 | 0.9985 ± 0.0012 | 0.9925 ± 0.0005 | 0.01198 ± 0.00179 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9996 ± 0.0001 | 0.9884 ± 0.0014 | 0.9966 ± 0.0009 | 0.9925 ± 0.0005 | 0.01034 ± 0.00123 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7841 ± 0.0133 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01424 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4693 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4850 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00154 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7591 | 0.9772 | 0.3734 | 0.5404 | 0.00769 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9867 ± 0.0032 | 0.9963 ± 0.0009 | 0.9915 ± 0.0018 | 0.01185 ± 0.00291 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9376 ± 0.0186 | 0.9837 ± 0.0014 | 0.6711 ± 0.0304 | 0.7976 ± 0.0217 | 0.00983 ± 0.00099 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7872 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01276 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.2423 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9171 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9973 | 0.9742 | 0.9935 | 0.9838 | 0.00840 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9710 | 1.0000 | 0.9853 | 0.00954 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9774 | 1.0000 | 0.9886 | 0.00739 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6210 | 0.5786 | 0.0455 | 0.0844 | 0.01060 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2021 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8910 ± 0.0096 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00272 ± 0.00461 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9771 | 0.9779 | 0.9775 | 0.00581 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9731 ± 0.0012 | 0.9997 ± 0.0000 | 0.9862 ± 0.0006 | 0.00700 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9985 ± 0.0007 | 0.9737 ± 0.0014 | 0.9998 ± 0.0000 | 0.9866 ± 0.0007 | 0.00683 ± 0.00038 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.6018 ± 0.0110 | 0.3006 ± 0.1386 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01094 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |

## Core binary results at the strict budget

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9445 ± 0.0000 | 0.8810 ± 0.0000 | 0.0013 ± 0.0000 | 0.0026 ± 0.0000 | 0.00015 ± 0.00000 | 0.00016 ± 0.00000 | 0.00041 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9920 | 0.0020 | 0.0039 | 0.00001 | 0.00001 | 0.00000 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9990 ± 0.0005 | 0.9934 ± 0.0008 | 0.9962 ± 0.0002 | 0.00082 ± 0.00047 | 0.00052 ± 0.00041 | 0.00216 ± 0.00130 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9992 ± 0.0003 | 0.9975 ± 0.0002 | 0.9925 ± 0.0019 | 0.9950 ± 0.0010 | 0.00217 ± 0.00015 | 0.00053 ± 0.00004 | 0.00570 ± 0.00037 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7836 ± 0.0132 | 0.0781 ± 0.0334 | 0.0001 ± 0.0001 | 0.0003 ± 0.0001 | 0.00134 ± 0.00015 | 0.00136 ± 0.00015 | 0.00375 ± 0.00044 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4801 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 | 0.00000 ± 0.00000 | 0.00000 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7565 | 0.9949 | 0.3734 | 0.5430 | 0.00166 | 0.00169 | 0.00470 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9980 ± 0.0002 | 0.7849 ± 0.1858 | 0.8708 ± 0.1144 | 0.00135 ± 0.00017 | 0.00136 ± 0.00015 | 0.00382 ± 0.00047 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9350 ± 0.0182 | 0.9976 ± 0.0002 | 0.3740 ± 0.0006 | 0.5441 ± 0.0007 | 0.00079 ± 0.00006 | 0.00080 ± 0.00006 | 0.00223 ± 0.00017 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.0576 ± 0.0214 | 0.0001 ± 0.0000 | 0.0001 ± 0.0001 | 0.00099 ± 0.00005 | 0.00101 ± 0.00005 | 0.00279 ± 0.00014 |
| random | primary | primary | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9972 | 0.9969 | 0.9519 | 0.9739 | 0.00093 | 0.00091 | 0.00238 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9971 | 1.0000 | 0.9985 | 0.00092 | 0.00088 | 0.00206 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9973 | 1.0000 | 0.9986 | 0.00087 | 0.00070 | 0.00195 |
| random | primary | primary | isolation_forest | 1 | 0.6160 | 0.1049 | 0.0004 | 0.0008 | 0.00115 | 0.00116 | 0.00307 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2009 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8825 ± 0.0093 | 0.9964 ± 0.0054 | 0.3497 ± 0.2809 | 0.4679 ± 0.3623 | 0.00006 ± 0.00000 | 0.00006 ± 0.00000 | 0.00017 ± 0.00000 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9758 | 0.0336 | 0.0649 | 0.00021 | 0.00021 | 0.00043 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9980 ± 0.0013 | 0.9945 ± 0.0016 | 0.9962 ± 0.0003 | 0.00049 ± 0.00033 | 0.00030 ± 0.00005 | 0.00114 ± 0.00089 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9984 ± 0.0013 | 0.9916 ± 0.0010 | 0.9950 ± 0.0002 | 0.00039 ± 0.00032 | 0.00020 ± 0.00002 | 0.00068 ± 0.00094 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3678 ± 0.0975 | 0.0021 ± 0.0007 | 0.0041 ± 0.0014 | 0.00087 ± 0.00007 | 0.00087 ± 0.00007 | 0.00237 ± 0.00020 |

## Core confusion counts, seed 42

| Split | Model | TP | FN | FP | TN |
|---|---|---|---|---|---|
| friday_calibrated | majority_class | 0 | 254,944 | 0 | 292,318 |
| friday_calibrated | single_feature | 95,085 | 159,859 | 2,376 | 289,942 |
| friday_calibrated | logistic_regression | 32,915 | 222,029 | 19 | 292,299 |
| friday_calibrated | random_forest | 254,877 | 67 | 7,656 | 284,662 |
| friday_calibrated | hist_gradient_boosting | 254,268 | 676 | 6,903 | 285,415 |
| friday_calibrated | isolation_forest | 40,527 | 214,417 | 4,150 | 288,168 |
| friday_holdout | majority_class | 0 | 254,944 | 0 | 292,318 |
| friday_holdout | single_feature | 37 | 254,907 | 443 | 291,875 |
| friday_holdout | logistic_regression | 95,207 | 159,737 | 2,218 | 290,100 |
| friday_holdout | random_forest | 254,151 | 793 | 3,689 | 288,629 |
| friday_holdout | hist_gradient_boosting | 175,689 | 79,255 | 5,738 | 286,580 |
| friday_holdout | isolation_forest | 2,724 | 252,220 | 3,719 | 288,599 |
| random | majority_class | 0 | 101,086 | 0 | 318,608 |
| random | single_feature | 50,823 | 50,263 | 28 | 318,580 |
| random | logistic_regression | 100,431 | 655 | 3,160 | 315,448 |
| random | random_forest | 101,084 | 2 | 3,156 | 315,452 |
| random | hist_gradient_boosting | 101,084 | 2 | 2,633 | 315,975 |
| random | isolation_forest | 4,599 | 96,487 | 3,350 | 315,258 |
| time_blocked_gap120 | majority_class | 0 | 83,048 | 0 | 330,384 |
| time_blocked_gap120 | single_feature | 42,511 | 40,537 | 20 | 330,364 |
| time_blocked_gap120 | logistic_regression | 81,216 | 1,832 | 1,904 | 328,480 |
| time_blocked_gap120 | random_forest | 83,020 | 28 | 2,665 | 327,719 |
| time_blocked_gap120 | hist_gradient_boosting | 83,030 | 18 | 2,793 | 327,591 |
| time_blocked_gap120 | isolation_forest | 3,084 | 79,964 | 3,616 | 326,768 |

## Flagged share by label: friday_calibrated

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 292,318 |  | 0.000 | 0.008 ± 0.000 | 0.000 | 0.025 ± 0.002 | 0.018 ± 0.007 | 0.014 ± 0.000 |
| Botnet | 736 |  | 0.000 | 0.000 ± 0.000 | 0.000 | 0.503 ± 0.427 | 0.051 ± 0.065 | 0.060 ± 0.000 |
| DDoS | 95,144 |  | 0.000 | 0.998 ± 0.000 | 0.328 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.145 ± 0.243 |
| Portscan | 159,064 |  | 0.000 | 0.001 ± 0.000 | 0.011 | 1.000 ± 0.000 | 0.999 ± 0.001 | 0.000 ± 0.000 |

## Flagged share by label: friday_holdout (no scans in training)

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 292,318 |  | 0.000 | 0.002 ± 0.000 | 0.008 | 0.018 ± 0.005 | 0.016 ± 0.006 | 0.013 ± 0.000 |
| Botnet | 736 |  | 0.000 | 0.000 ± 0.000 | 0.000 | 0.056 ± 0.005 | 0.000 ± 0.000 | 0.060 ± 0.000 |
| DDoS | 95,144 |  | 0.000 | 0.000 ± 0.000 | 1.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.015 ± 0.014 |
| Portscan | 159,064 |  | 0.000 | 0.000 ± 0.000 | 0.001 | 0.998 ± 0.001 | 0.478 ± 0.049 | 0.000 ± 0.000 |

## Flagged share by label: time_blocked_gap120

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 330,384 |  | 0.000 | 0.003 ± 0.005 | 0.006 | 0.008 ± 0.000 | 0.008 ± 0.000 | 0.011 ± 0.000 |
| Botnet | 162 |  | 0.000 | 0.000 ± 0.000 | 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.086 ± 0.000 |
| DDoS | 16,145 |  | 0.000 | 0.965 ± 0.028 | 0.999 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.030 ± 0.052 |
| DoS GoldenEye | 3,071 |  | 0.000 | 0.701 ± 0.007 | 0.693 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.180 ± 0.038 |
| DoS Hulk | 25,043 |  | 0.000 | 0.997 ± 0.003 | 0.996 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.006 ± 0.008 |
| DoS Slowhttptest | 269 |  | 0.000 | 0.000 ± 0.000 | 0.401 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.731 ± 0.004 |
| DoS Slowloris | 640 |  | 0.000 | 0.000 ± 0.000 | 0.934 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.448 ± 0.145 |
| FTP-Patator | 788 |  | 0.000 | 0.000 ± 0.000 | 0.995 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| Heartbleed | 3 | LOW | 0.000 | 0.333 ± 0.577 | 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 |
| Infiltration | 8 | LOW | 0.000 | 0.000 ± 0.000 | 0.250 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.375 ± 0.000 |
| Infiltration - Portscan | 16,244 |  | 0.000 | 0.000 ± 0.000 | 0.987 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| Portscan | 20,069 |  | 0.000 | 0.002 ± 0.001 | 0.996 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| SSH-Patator | 590 |  | 0.000 | 0.000 ± 0.000 | 0.859 | 0.960 ± 0.002 | 0.992 ± 0.004 | 0.002 ± 0.001 |
| Web Attack - Brute Force | 13 | LOW | 0.000 | 0.000 ± 0.000 | 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.333 ± 0.577 |
| Web Attack - XSS | 3 | LOW | 0.000 | 0.333 ± 0.577 | 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.556 ± 0.509 |

## Multiclass

| Model | Seeds | Macro F1 | Attacks only | Balanced accuracy |
|---|---|---|---|---|
| majority_class | 1 | 0.0808 | 0.0000 | 0.0909 |
| single_feature | 3 | 0.4272 ± 0.0335 | 0.3898 ± 0.0305 | 0.7398 ± 0.0191 |
| logistic_regression | 1 | 0.8429 | 0.8275 | 0.8767 |
| random_forest | 3 | 0.8928 ± 0.0080 | 0.8823 ± 0.0088 | 0.8684 ± 0.0025 |
| hist_gradient_boosting | 3 | 0.8887 ± 0.0032 | 0.8777 ± 0.0035 | 0.8707 ± 0.0038 |

| Class | Flows | Confidence | majority_class (P / R) | single_feature (P / R) | logistic_regression (P / R) | random_forest (P / R) | hist_gradient_boosting (P / R) |
|---|---|---|---|---|---|---|---|
| BENIGN | 330,384 |  | 0.799 / 1.000 | 0.999 ± 0.000 / 0.672 ± 0.091 | 0.999 / 0.994 | 0.998 ± 0.000 / 0.998 ± 0.000 | 0.998 ± 0.000 / 1.000 ± 0.000 |
| Botnet | 162 |  | 0.000 / 0.000 | 0.021 ± 0.010 / 0.889 ± 0.053 | 0.579 / 1.000 | 1.000 ± 0.000 / 0.988 ± 0.000 | 1.000 ± 0.000 / 0.996 ± 0.007 |
| DDoS | 16,145 |  | 0.000 / 0.000 | 0.570 ± 0.059 / 0.854 ± 0.120 | 0.986 / 0.999 | 1.000 ± 0.000 / 0.999 ± 0.000 | 1.000 ± 0.000 / 0.999 ± 0.000 |
| DoS GoldenEye | 3,071 |  | 0.000 / 0.000 | 0.082 ± 0.025 / 0.694 ± 0.035 | 0.972 / 0.970 | 1.000 ± 0.000 / 0.901 ± 0.024 | 1.000 ± 0.000 / 0.954 ± 0.009 |
| DoS Hulk | 25,043 |  | 0.000 / 0.000 | 0.477 ± 0.018 / 0.759 ± 0.057 | 0.997 / 1.000 | 0.999 ± 0.000 / 1.000 ± 0.000 | 0.997 ± 0.004 / 1.000 ± 0.000 |
| DoS Slowhttptest | 269 |  | 0.000 / 0.000 | 0.005 ± 0.007 / 0.088 ± 0.088 | 0.232 / 0.535 | 0.491 ± 0.318 / 0.311 ± 0.009 | 0.293 ± 0.009 / 0.337 ± 0.015 |
| DoS Slowloris | 640 |  | 0.000 / 0.000 | 0.011 ± 0.000 / 0.487 ± 0.249 | 0.892 / 0.439 | 0.968 ± 0.017 / 0.557 ± 0.002 | 0.997 ± 0.000 / 0.485 ± 0.035 |
| FTP-Patator | 788 |  | 0.000 / 0.000 | 0.497 ± 0.351 / 0.986 ± 0.001 | 0.990 / 0.991 | 1.000 ± 0.000 / 0.991 ± 0.004 | 1.000 ± 0.000 / 0.997 ± 0.001 |
| Infiltration - Portscan | 16,244 |  | 0.000 / 0.000 | 0.799 ± 0.255 / 0.768 ± 0.014 | 0.844 / 0.811 | 0.899 ± 0.000 / 0.920 ± 0.000 | 0.934 ± 0.000 / 0.922 ± 0.000 |
| Portscan | 20,069 |  | 0.000 / 0.000 | 0.811 ± 0.026 / 0.989 ± 0.002 | 0.859 / 0.936 | 0.936 ± 0.001 / 0.944 ± 0.000 | 0.937 ± 0.000 / 0.944 ± 0.000 |
| SSH-Patator | 590 |  | 0.000 / 0.000 | 0.081 ± 0.061 / 0.951 ± 0.006 | 0.941 / 0.968 | 1.000 ± 0.000 / 0.944 ± 0.000 | 1.000 ± 0.000 / 0.944 ± 0.000 |

## Gap sensitivity

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| time_blocked_gap0 | primary | primary | hist_gradient_boosting | 1 | 1.0000 | 0.9771 | 0.9999 | 0.9883 | 0.00745 | 0.00651 | 0.01930 |
| time_blocked_gap300 | primary | primary | hist_gradient_boosting | 1 | 0.9999 | 0.9523 | 0.9999 | 0.9755 | 0.00777 | 0.00662 | 0.01795 |
| time_blocked_gap600 | primary | primary | hist_gradient_boosting | 1 | 0.9937 | 0.8790 | 0.9992 | 0.9353 | 0.00815 | 0.00731 | 0.02156 |

## Protocol ablation, all flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9445 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00813 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9994 | 0.1291 | 0.2287 | 0.00006 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9719 ± 0.0019 | 0.9985 ± 0.0012 | 0.9851 ± 0.0005 | 0.02515 ± 0.00177 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9992 ± 0.0003 | 0.9799 ± 0.0073 | 0.9966 ± 0.0009 | 0.9882 ± 0.0033 | 0.01790 ± 0.00657 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7836 ± 0.0132 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01404 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_calibrated | primary | primary_no_protocol | logistic_regression | 1 | 0.9950 | 0.9998 | 0.1956 | 0.3272 | 0.00004 | 0.00004 | 0.00010 |
| friday_calibrated | primary | primary_no_protocol | random_forest | 3 | 0.9999 ± 0.0000 | 0.9720 ± 0.0009 | 0.9987 ± 0.0008 | 0.9851 ± 0.0008 | 0.02513 ± 0.00079 | 0.01196 ± 0.00080 | 0.06746 ± 0.00185 |
| friday_calibrated | primary | primary_no_protocol | hist_gradient_boosting | 3 | 0.9967 ± 0.0042 | 0.9830 ± 0.0065 | 0.9931 ± 0.0060 | 0.9880 ± 0.0037 | 0.01499 ± 0.00592 | 0.00969 ± 0.00124 | 0.03865 ± 0.01663 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7565 | 0.9772 | 0.3734 | 0.5404 | 0.00759 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9798 ± 0.0052 | 0.9963 ± 0.0009 | 0.9880 ± 0.0030 | 0.01795 ± 0.00471 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9350 ± 0.0182 | 0.9744 ± 0.0082 | 0.6711 ± 0.0304 | 0.7944 ± 0.0190 | 0.01557 ± 0.00563 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01258 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| friday_holdout | primary | primary_no_protocol | logistic_regression | 1 | 0.7188 | 0.9786 | 0.3734 | 0.5406 | 0.00711 | 0.00721 | 0.02008 |
| friday_holdout | primary | primary_no_protocol | random_forest | 3 | 0.9975 ± 0.0011 | 0.9834 ± 0.0050 | 0.9951 ± 0.0019 | 0.9892 ± 0.0017 | 0.01466 ± 0.00449 | 0.01026 ± 0.00329 | 0.04095 ± 0.01247 |
| friday_holdout | primary | primary_no_protocol | hist_gradient_boosting | 3 | 0.9350 ± 0.0182 | 0.9744 ± 0.0082 | 0.6711 ± 0.0304 | 0.7944 ± 0.0190 | 0.01557 ± 0.00563 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| random | primary | primary | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9972 | 0.9695 | 0.9935 | 0.9814 | 0.00992 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9697 | 1.0000 | 0.9846 | 0.00991 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9746 | 1.0000 | 0.9871 | 0.00826 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6160 | 0.5786 | 0.0455 | 0.0844 | 0.01051 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2009 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8825 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9771 | 0.9779 | 0.9775 | 0.00576 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9689 ± 0.0012 | 0.9997 ± 0.0000 | 0.9840 ± 0.0006 | 0.00807 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9692 ± 0.0015 | 0.9998 ± 0.0000 | 0.9842 ± 0.0008 | 0.00800 ± 0.00041 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3005 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |
| time_blocked_gap120 | primary | primary_no_protocol | logistic_regression | 1 | 0.9715 | 0.9773 | 0.9770 | 0.9772 | 0.00570 | 0.00574 | 0.01541 |
| time_blocked_gap120 | primary | primary_no_protocol | random_forest | 3 | 0.9999 ± 0.0000 | 0.9689 ± 0.0009 | 0.9997 ± 0.0000 | 0.9840 ± 0.0004 | 0.00808 ± 0.00023 | 0.00701 ± 0.00023 | 0.02087 ± 0.00063 |
| time_blocked_gap120 | primary | primary_no_protocol | hist_gradient_boosting | 3 | 0.9987 ± 0.0006 | 0.9698 ± 0.0027 | 0.9997 ± 0.0001 | 0.9845 ± 0.0013 | 0.00784 ± 0.00071 | 0.00697 ± 0.00027 | 0.02005 ± 0.00263 |

## Protocol ablation, UDP flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.0000 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00002 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.1000 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.0002 ± 0.0004 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00248 ± 0.00014 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.0013 ± 0.0016 | 0.0008 ± 0.0014 | 0.3333 ± 0.5774 | 0.0016 ± 0.0028 | 0.00355 ± 0.00120 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00663 ± 0.00067 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_calibrated | primary | primary_no_protocol | logistic_regression | 1 | 0.0012 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00004 | 0.00010 |
| friday_calibrated | primary | primary_no_protocol | random_forest | 3 | 0.0003 ± 0.0006 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00145 ± 0.00022 | 0.01196 ± 0.00080 | 0.06746 ± 0.00185 |
| friday_calibrated | primary | primary_no_protocol | hist_gradient_boosting | 3 | 0.0001 ± 0.0001 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00196 ± 0.00163 | 0.00969 ± 0.00124 | 0.03865 ± 0.01663 |
| friday_holdout | primary | primary | majority_class | 1 | 0.0000 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.0000 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.0033 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00033 ± 0.00017 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.0001 ± 0.0001 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00001 ± 0.00001 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00579 ± 0.00081 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| friday_holdout | primary | primary_no_protocol | logistic_regression | 1 | 0.0101 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00721 | 0.02008 |
| friday_holdout | primary | primary_no_protocol | random_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00020 ± 0.00013 | 0.01026 ± 0.00329 | 0.04095 ± 0.01247 |
| friday_holdout | primary | primary_no_protocol | hist_gradient_boosting | 3 | 0.0001 ± 0.0001 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00001 ± 0.00001 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| random | primary | primary | majority_class | 1 | 0.0003 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.0132 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.1005 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 0.9614 | 0.1111 | 1.0000 | 0.2000 | 0.00204 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.8615 | 0.2988 | 0.9608 | 0.4558 | 0.00058 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.0022 | 0.0000 | 0.0000 | 0.0000 | 0.00556 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.0003 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.0171 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.2094 | 0.0000 | 0.0000 | 0.0000 | 0.00001 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9656 ± 0.0016 | 0.4807 ± 0.0830 | 0.9839 ± 0.0000 | 0.6430 ± 0.0769 | 0.00033 ± 0.00012 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.5109 ± 0.1450 | 0.4384 ± 0.0499 | 0.9462 ± 0.0093 | 0.5979 ± 0.0438 | 0.00036 ± 0.00007 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.0035 ± 0.0002 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00440 ± 0.00026 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |
| time_blocked_gap120 | primary | primary_no_protocol | logistic_regression | 1 | 0.2693 | 0.5714 | 0.0645 | 0.1159 | 0.00001 | 0.00574 | 0.01541 |
| time_blocked_gap120 | primary | primary_no_protocol | random_forest | 3 | 0.9628 ± 0.0056 | 0.5240 ± 0.0309 | 0.9839 ± 0.0000 | 0.6835 ± 0.0260 | 0.00027 ± 0.00003 | 0.00701 ± 0.00023 | 0.02087 ± 0.00063 |
| time_blocked_gap120 | primary | primary_no_protocol | hist_gradient_boosting | 3 | 0.5826 ± 0.1521 | 0.3696 ± 0.1422 | 0.9516 ± 0.0323 | 0.5194 ± 0.1507 | 0.00059 ± 0.00042 | 0.00697 ± 0.00027 | 0.02005 ± 0.00263 |

## Feature ablation

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | no_timing | random_forest | 3 | 0.9946 ± 0.0036 | 0.9739 ± 0.0007 | 0.9945 ± 0.0011 | 0.9841 ± 0.0003 | 0.02327 ± 0.00067 | 0.01004 ± 0.00067 | 0.06364 ± 0.00184 |
| friday_calibrated | primary | no_timing | hist_gradient_boosting | 3 | 0.9798 ± 0.0087 | 0.9823 ± 0.0030 | 0.6820 ± 0.0002 | 0.8051 ± 0.0011 | 0.01075 ± 0.00182 | 0.01090 ± 0.00185 | 0.02592 ± 0.00479 |
| friday_calibrated | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9445 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00813 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9994 | 0.1291 | 0.2287 | 0.00006 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9719 ± 0.0019 | 0.9985 ± 0.0012 | 0.9851 ± 0.0005 | 0.02515 ± 0.00177 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9992 ± 0.0003 | 0.9799 ± 0.0073 | 0.9966 ± 0.0009 | 0.9882 ± 0.0033 | 0.01790 ± 0.00657 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7836 ± 0.0132 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01404 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_calibrated | primary | strict | random_forest | 3 | 0.9999 ± 0.0000 | 0.9737 ± 0.0007 | 0.9974 ± 0.0002 | 0.9854 ± 0.0004 | 0.02353 ± 0.00064 | 0.01038 ± 0.00071 | 0.06397 ± 0.00158 |
| friday_calibrated | primary | strict | hist_gradient_boosting | 3 | 0.9990 ± 0.0005 | 0.9832 ± 0.0047 | 0.9953 ± 0.0026 | 0.9892 ± 0.0031 | 0.01487 ± 0.00422 | 0.00412 ± 0.00067 | 0.04101 ± 0.01206 |
| friday_calibrated | primary | timing_only | random_forest | 3 | 0.9912 ± 0.0013 | 0.9863 ± 0.0052 | 0.8436 ± 0.0068 | 0.9094 ± 0.0051 | 0.01026 ± 0.00393 | 0.00761 ± 0.00054 | 0.02677 ± 0.01027 |
| friday_calibrated | primary | timing_only | hist_gradient_boosting | 3 | 0.9851 ± 0.0005 | 0.9858 ± 0.0014 | 0.7985 ± 0.0273 | 0.8821 ± 0.0162 | 0.01009 ± 0.00129 | 0.00856 ± 0.00117 | 0.02018 ± 0.00334 |
| friday_calibrated | primary | with_destination_port | random_forest | 3 | 0.9999 ± 0.0000 | 0.9737 ± 0.0028 | 0.9999 ± 0.0001 | 0.9866 ± 0.0014 | 0.02358 ± 0.00255 | 0.00981 ± 0.00259 | 0.06395 ± 0.00614 |
| friday_calibrated | primary | with_destination_port | hist_gradient_boosting | 3 | 0.9994 ± 0.0003 | 0.9754 ± 0.0008 | 0.9981 ± 0.0012 | 0.9866 ± 0.0002 | 0.02195 ± 0.00080 | 0.00815 ± 0.00081 | 0.05873 ± 0.00280 |
| friday_holdout | primary | no_timing | random_forest | 3 | 0.6665 ± 0.0002 | 0.9642 ± 0.0019 | 0.3754 ± 0.0012 | 0.5404 ± 0.0014 | 0.01215 ± 0.00066 | 0.01232 ± 0.00067 | 0.03414 ± 0.00185 |
| friday_holdout | primary | no_timing | hist_gradient_boosting | 3 | 0.8870 ± 0.0248 | 0.9727 ± 0.0030 | 0.3737 ± 0.0001 | 0.5399 ± 0.0004 | 0.00916 ± 0.00105 | 0.00929 ± 0.00107 | 0.02588 ± 0.00297 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7565 | 0.9772 | 0.3734 | 0.5404 | 0.00759 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9798 ± 0.0052 | 0.9963 ± 0.0009 | 0.9880 ± 0.0030 | 0.01795 ± 0.00471 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9350 ± 0.0182 | 0.9744 ± 0.0082 | 0.6711 ± 0.0304 | 0.7944 ± 0.0190 | 0.01557 ± 0.00563 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01258 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| friday_holdout | primary | strict | random_forest | 3 | 0.9943 ± 0.0009 | 0.9805 ± 0.0037 | 0.9960 ± 0.0006 | 0.9882 ± 0.0019 | 0.01731 ± 0.00331 | 0.01115 ± 0.00201 | 0.04789 ± 0.00920 |
| friday_holdout | primary | strict | hist_gradient_boosting | 3 | 0.9281 ± 0.0184 | 0.9635 ± 0.0017 | 0.3738 ± 0.0000 | 0.5386 ± 0.0002 | 0.01236 ± 0.00059 | 0.01254 ± 0.00059 | 0.03491 ± 0.00166 |
| friday_holdout | primary | timing_only | random_forest | 3 | 0.9873 ± 0.0042 | 0.9898 ± 0.0050 | 0.6282 ± 0.2740 | 0.7429 ± 0.2331 | 0.00487 ± 0.00084 | 0.00493 ± 0.00086 | 0.01353 ± 0.00243 |
| friday_holdout | primary | timing_only | hist_gradient_boosting | 3 | 0.8919 ± 0.0252 | 0.9601 ± 0.0015 | 0.3189 ± 0.0168 | 0.4786 ± 0.0191 | 0.01156 ± 0.00024 | 0.01172 ± 0.00024 | 0.03263 ± 0.00067 |
| friday_holdout | primary | with_destination_port | random_forest | 3 | 0.9976 ± 0.0019 | 0.9786 ± 0.0104 | 0.9969 ± 0.0001 | 0.9876 ± 0.0052 | 0.01910 ± 0.00941 | 0.01012 ± 0.00264 | 0.05298 ± 0.02609 |
| friday_holdout | primary | with_destination_port | hist_gradient_boosting | 3 | 0.9519 ± 0.0171 | 0.9853 ± 0.0044 | 0.3765 ± 0.0025 | 0.5448 ± 0.0030 | 0.00491 ± 0.00148 | 0.00498 ± 0.00150 | 0.01384 ± 0.00418 |
| random | primary | primary | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9972 | 0.9695 | 0.9935 | 0.9814 | 0.00992 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9697 | 1.0000 | 0.9846 | 0.00991 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9746 | 1.0000 | 0.9871 | 0.00826 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6160 | 0.5786 | 0.0455 | 0.0844 | 0.01051 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | no_timing | random_forest | 3 | 0.9998 ± 0.0000 | 0.9720 ± 0.0012 | 0.9981 ± 0.0003 | 0.9849 ± 0.0005 | 0.00721 ± 0.00031 | 0.00623 ± 0.00036 | 0.01805 ± 0.00086 |
| time_blocked_gap120 | primary | no_timing | hist_gradient_boosting | 3 | 0.9994 ± 0.0007 | 0.9725 ± 0.0010 | 0.9982 ± 0.0002 | 0.9852 ± 0.0005 | 0.00709 ± 0.00026 | 0.00602 ± 0.00027 | 0.01738 ± 0.00082 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2009 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8825 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9771 | 0.9779 | 0.9775 | 0.00576 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9689 ± 0.0012 | 0.9997 ± 0.0000 | 0.9840 ± 0.0006 | 0.00807 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9692 ± 0.0015 | 0.9998 ± 0.0000 | 0.9842 ± 0.0008 | 0.00800 ± 0.00041 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3005 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |
| time_blocked_gap120 | primary | strict | random_forest | 3 | 0.9997 ± 0.0000 | 0.9698 ± 0.0003 | 0.9997 ± 0.0000 | 0.9845 ± 0.0002 | 0.00783 ± 0.00008 | 0.00681 ± 0.00010 | 0.02062 ± 0.00019 |
| time_blocked_gap120 | primary | strict | hist_gradient_boosting | 3 | 0.9877 ± 0.0131 | 0.9681 ± 0.0019 | 0.9990 ± 0.0010 | 0.9833 ± 0.0015 | 0.00828 ± 0.00050 | 0.00719 ± 0.00046 | 0.01968 ± 0.00117 |
| time_blocked_gap120 | primary | timing_only | random_forest | 3 | 0.9982 ± 0.0001 | 0.9670 ± 0.0004 | 0.9971 ± 0.0000 | 0.9818 ± 0.0002 | 0.00855 ± 0.00010 | 0.00754 ± 0.00010 | 0.02210 ± 0.00105 |
| time_blocked_gap120 | primary | timing_only | hist_gradient_boosting | 3 | 0.9866 ± 0.0009 | 0.9676 ± 0.0003 | 0.9968 ± 0.0006 | 0.9820 ± 0.0004 | 0.00839 ± 0.00008 | 0.00751 ± 0.00010 | 0.01813 ± 0.00037 |
| time_blocked_gap120 | primary | with_destination_port | random_forest | 3 | 0.9999 ± 0.0000 | 0.9679 ± 0.0005 | 0.9999 ± 0.0000 | 0.9837 ± 0.0003 | 0.00834 ± 0.00013 | 0.00679 ± 0.00013 | 0.02206 ± 0.00038 |
| time_blocked_gap120 | primary | with_destination_port | hist_gradient_boosting | 3 | 0.9991 ± 0.0008 | 0.9679 ± 0.0012 | 0.9999 ± 0.0000 | 0.9837 ± 0.0006 | 0.00833 ± 0.00033 | 0.00665 ± 0.00030 | 0.02136 ± 0.00120 |

## Attempted label sensitivity, all flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | attempted_category_specific | primary | logistic_regression | 1 | 0.9945 | 0.9993 | 0.0821 | 0.1517 | 0.00005 | 0.00005 | 0.00010 |
| friday_calibrated | attempted_category_specific | primary | random_forest | 3 | 0.9996 ± 0.0001 | 0.9872 ± 0.0008 | 0.9992 ± 0.0000 | 0.9931 ± 0.0004 | 0.01168 ± 0.00072 | 0.01168 ± 0.00072 | 0.03038 ± 0.00211 |
| friday_calibrated | attempted_category_specific | primary | hist_gradient_boosting | 3 | 0.9994 ± 0.0004 | 0.9886 ± 0.0012 | 0.9913 ± 0.0100 | 0.9899 ± 0.0045 | 0.01027 ± 0.00114 | 0.01027 ± 0.00114 | 0.02510 ± 0.00583 |
| friday_calibrated | attempted_excluded | primary | logistic_regression | 1 | 0.9954 | 0.9993 | 0.1128 | 0.2028 | 0.00007 | 0.00007 | 0.00013 |
| friday_calibrated | attempted_excluded | primary | random_forest | 3 | 1.0000 ± 0.0000 | 0.9862 ± 0.0007 | 0.9994 ± 0.0008 | 0.9927 ± 0.0003 | 0.01241 ± 0.00062 | 0.01241 ± 0.00062 | 0.03274 ± 0.00190 |
| friday_calibrated | attempted_excluded | primary | hist_gradient_boosting | 3 | 0.9978 ± 0.0024 | 0.9893 ± 0.0023 | 0.9941 ± 0.0039 | 0.9917 ± 0.0023 | 0.00947 ± 0.00211 | 0.00947 ± 0.00211 | 0.02295 ± 0.00403 |
| friday_calibrated | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9445 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00813 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9994 | 0.1291 | 0.2287 | 0.00006 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9719 ± 0.0019 | 0.9985 ± 0.0012 | 0.9851 ± 0.0005 | 0.02515 ± 0.00177 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9992 ± 0.0003 | 0.9799 ± 0.0073 | 0.9966 ± 0.0009 | 0.9882 ± 0.0033 | 0.01790 ± 0.00657 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7836 ± 0.0132 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01404 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7565 | 0.9772 | 0.3734 | 0.5404 | 0.00759 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9798 ± 0.0052 | 0.9963 ± 0.0009 | 0.9880 ± 0.0030 | 0.01795 ± 0.00471 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9350 ± 0.0182 | 0.9744 ± 0.0082 | 0.6711 ± 0.0304 | 0.7944 ± 0.0190 | 0.01557 ± 0.00563 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01258 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9972 | 0.9695 | 0.9935 | 0.9814 | 0.00992 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9697 | 1.0000 | 0.9846 | 0.00991 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9746 | 1.0000 | 0.9871 | 0.00826 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6160 | 0.5786 | 0.0455 | 0.0844 | 0.01051 | 0.01060 | 0.01882 |
| time_blocked_gap120 | attempted_category_specific | primary | logistic_regression | 1 | 0.9760 | 0.9757 | 0.9771 | 0.9764 | 0.00628 | 0.00626 | 0.01703 |
| time_blocked_gap120 | attempted_category_specific | primary | random_forest | 3 | 0.9995 ± 0.0001 | 0.9695 ± 0.0006 | 0.9976 ± 0.0000 | 0.9833 ± 0.0003 | 0.00809 ± 0.00016 | 0.00691 ± 0.00015 | 0.02126 ± 0.00042 |
| time_blocked_gap120 | attempted_category_specific | primary | hist_gradient_boosting | 3 | 0.9978 ± 0.0025 | 0.9710 ± 0.0036 | 0.9977 ± 0.0001 | 0.9842 ± 0.0018 | 0.00767 ± 0.00098 | 0.00636 ± 0.00095 | 0.01937 ± 0.00249 |
| time_blocked_gap120 | attempted_excluded | primary | logistic_regression | 1 | 0.9721 | 0.9773 | 0.9778 | 0.9776 | 0.00576 | 0.00576 | 0.01554 |
| time_blocked_gap120 | attempted_excluded | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9709 ± 0.0002 | 0.9998 ± 0.0001 | 0.9851 ± 0.0001 | 0.00759 ± 0.00005 | 0.00759 ± 0.00005 | 0.02013 ± 0.00022 |
| time_blocked_gap120 | attempted_excluded | primary | hist_gradient_boosting | 3 | 0.9976 ± 0.0004 | 0.9686 ± 0.0006 | 0.9998 ± 0.0001 | 0.9839 ± 0.0004 | 0.00822 ± 0.00016 | 0.00822 ± 0.00016 | 0.02148 ± 0.00042 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2009 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8825 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9771 | 0.9779 | 0.9775 | 0.00576 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9689 ± 0.0012 | 0.9997 ± 0.0000 | 0.9840 ± 0.0006 | 0.00807 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9692 ± 0.0015 | 0.9998 ± 0.0000 | 0.9842 ± 0.0008 | 0.00800 ± 0.00041 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3005 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |

## Attempted label sensitivity, common population without Attempted flows

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | attempted_category_specific | primary | logistic_regression | 1 | 0.9951 | 0.9993 | 0.0834 | 0.1540 | 0.00005 | 0.00005 | 0.00010 |
| friday_calibrated | attempted_category_specific | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9870 ± 0.0008 | 0.9998 ± 0.0000 | 0.9934 ± 0.0004 | 0.01168 ± 0.00072 | 0.01168 ± 0.00072 | 0.03038 ± 0.00211 |
| friday_calibrated | attempted_category_specific | primary | hist_gradient_boosting | 3 | 0.9995 ± 0.0003 | 0.9885 ± 0.0013 | 0.9961 ± 0.0016 | 0.9923 ± 0.0002 | 0.01027 ± 0.00114 | 0.01027 ± 0.00114 | 0.02510 ± 0.00583 |
| friday_calibrated | attempted_excluded | primary | logistic_regression | 1 | 0.9954 | 0.9993 | 0.1128 | 0.2028 | 0.00007 | 0.00007 | 0.00013 |
| friday_calibrated | attempted_excluded | primary | random_forest | 3 | 1.0000 ± 0.0000 | 0.9862 ± 0.0007 | 0.9994 ± 0.0008 | 0.9927 ± 0.0003 | 0.01241 ± 0.00062 | 0.01241 ± 0.00062 | 0.03274 ± 0.00190 |
| friday_calibrated | attempted_excluded | primary | hist_gradient_boosting | 3 | 0.9978 ± 0.0024 | 0.9893 ± 0.0023 | 0.9941 ± 0.0039 | 0.9917 ± 0.0023 | 0.00947 ± 0.00211 | 0.00947 ± 0.00211 | 0.02295 ± 0.00403 |
| friday_calibrated | primary | primary | majority_class | 1 | 0.4693 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9531 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00824 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9994 | 0.1291 | 0.2287 | 0.00007 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9866 ± 0.0020 | 0.9985 ± 0.0012 | 0.9925 ± 0.0005 | 0.01198 ± 0.00179 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9996 ± 0.0001 | 0.9884 ± 0.0014 | 0.9966 ± 0.0009 | 0.9925 ± 0.0005 | 0.01034 ± 0.00123 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7841 ± 0.0133 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01424 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4693 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4850 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00154 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7591 | 0.9772 | 0.3734 | 0.5404 | 0.00769 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9867 ± 0.0032 | 0.9963 ± 0.0009 | 0.9915 ± 0.0018 | 0.01185 ± 0.00291 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9376 ± 0.0186 | 0.9837 ± 0.0014 | 0.6711 ± 0.0304 | 0.7976 ± 0.0217 | 0.00983 ± 0.00099 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7872 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01276 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.2423 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9171 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9973 | 0.9742 | 0.9935 | 0.9838 | 0.00840 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9710 | 1.0000 | 0.9853 | 0.00954 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9774 | 1.0000 | 0.9886 | 0.00739 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6210 | 0.5786 | 0.0455 | 0.0844 | 0.01060 | 0.01060 | 0.01882 |
| time_blocked_gap120 | attempted_category_specific | primary | logistic_regression | 1 | 0.9769 | 0.9754 | 0.9788 | 0.9771 | 0.00626 | 0.00626 | 0.01703 |
| time_blocked_gap120 | attempted_category_specific | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9735 ± 0.0006 | 0.9996 ± 0.0000 | 0.9864 ± 0.0003 | 0.00691 ± 0.00015 | 0.00691 ± 0.00015 | 0.02126 ± 0.00042 |
| time_blocked_gap120 | attempted_category_specific | primary | hist_gradient_boosting | 3 | 0.9979 ± 0.0026 | 0.9755 ± 0.0036 | 0.9997 ± 0.0001 | 0.9875 ± 0.0018 | 0.00636 ± 0.00095 | 0.00636 ± 0.00095 | 0.01937 ± 0.00249 |
| time_blocked_gap120 | attempted_excluded | primary | logistic_regression | 1 | 0.9721 | 0.9773 | 0.9778 | 0.9776 | 0.00576 | 0.00576 | 0.01554 |
| time_blocked_gap120 | attempted_excluded | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9709 ± 0.0002 | 0.9998 ± 0.0001 | 0.9851 ± 0.0001 | 0.00759 ± 0.00005 | 0.00759 ± 0.00005 | 0.02013 ± 0.00022 |
| time_blocked_gap120 | attempted_excluded | primary | hist_gradient_boosting | 3 | 0.9976 ± 0.0004 | 0.9686 ± 0.0006 | 0.9998 ± 0.0001 | 0.9839 ± 0.0004 | 0.00822 ± 0.00016 | 0.00822 ± 0.00016 | 0.02148 ± 0.00042 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2021 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8910 ± 0.0096 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00272 ± 0.00461 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9771 | 0.9779 | 0.9775 | 0.00581 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9731 ± 0.0012 | 0.9997 ± 0.0000 | 0.9862 ± 0.0006 | 0.00700 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9985 ± 0.0007 | 0.9737 ± 0.0014 | 0.9998 ± 0.0000 | 0.9866 ± 0.0007 | 0.00683 ± 0.00038 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.6018 ± 0.0110 | 0.3006 ± 0.1386 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01094 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |

## Protocol 0 sensitivity

| Split | Scenario | Features | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_calibrated | primary | primary | single_feature | 3 | 0.9445 ± 0.0000 | 0.9756 ± 0.0000 | 0.3730 ± 0.0000 | 0.5396 ± 0.0000 | 0.00813 ± 0.00000 | 0.00824 ± 0.00000 | 0.02293 ± 0.00000 |
| friday_calibrated | primary | primary | logistic_regression | 1 | 0.9955 | 0.9994 | 0.1291 | 0.2287 | 0.00006 | 0.00007 | 0.00013 |
| friday_calibrated | primary | primary | random_forest | 3 | 0.9998 ± 0.0002 | 0.9719 ± 0.0019 | 0.9985 ± 0.0012 | 0.9851 ± 0.0005 | 0.02515 ± 0.00177 | 0.01198 ± 0.00179 | 0.06541 ± 0.00498 |
| friday_calibrated | primary | primary | hist_gradient_boosting | 3 | 0.9992 ± 0.0003 | 0.9799 ± 0.0073 | 0.9966 ± 0.0009 | 0.9882 ± 0.0033 | 0.01790 ± 0.00657 | 0.01034 ± 0.00123 | 0.04396 ± 0.01992 |
| friday_calibrated | primary | primary | isolation_forest | 3 | 0.7836 ± 0.0132 | 0.3782 ± 0.4600 | 0.0544 ± 0.0906 | 0.0929 ± 0.1538 | 0.01404 ± 0.00026 | 0.01424 ± 0.00026 | 0.02739 ± 0.00195 |
| friday_calibrated | protocol_zero_included | primary | logistic_regression | 1 | 0.9950 | 0.9994 | 0.1011 | 0.1837 | 0.00005 | 0.00006 | 0.00010 |
| friday_calibrated | protocol_zero_included | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9721 ± 0.0008 | 0.9993 ± 0.0009 | 0.9855 ± 0.0005 | 0.02502 ± 0.00079 | 0.01187 ± 0.00080 | 0.06639 ± 0.00237 |
| friday_calibrated | protocol_zero_included | primary | hist_gradient_boosting | 3 | 0.9946 ± 0.0043 | 0.9805 ± 0.0066 | 0.9877 ± 0.0116 | 0.9840 ± 0.0081 | 0.01711 ± 0.00574 | 0.00852 ± 0.00265 | 0.04533 ± 0.01845 |
| friday_holdout | primary | primary | majority_class | 1 | 0.4659 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| friday_holdout | primary | primary | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 | 0.00154 ± 0.00000 | 0.00428 ± 0.00000 |
| friday_holdout | primary | primary | logistic_regression | 1 | 0.7565 | 0.9772 | 0.3734 | 0.5404 | 0.00759 | 0.00769 | 0.02143 |
| friday_holdout | primary | primary | random_forest | 3 | 0.9973 ± 0.0006 | 0.9798 ± 0.0052 | 0.9963 ± 0.0009 | 0.9880 ± 0.0030 | 0.01795 ± 0.00471 | 0.01185 ± 0.00291 | 0.04993 ± 0.01303 |
| friday_holdout | primary | primary | hist_gradient_boosting | 3 | 0.9350 ± 0.0182 | 0.9744 ± 0.0082 | 0.6711 ± 0.0304 | 0.7944 ± 0.0190 | 0.01557 ± 0.00563 | 0.00983 ± 0.00099 | 0.04394 ± 0.01587 |
| friday_holdout | primary | primary | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01258 ± 0.00031 | 0.01276 ± 0.00031 | 0.02482 ± 0.00237 |
| random | primary | primary | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| random | primary | primary | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 | 0.00009 | 0.00024 |
| random | primary | primary | logistic_regression | 1 | 0.9972 | 0.9695 | 0.9935 | 0.9814 | 0.00992 | 0.00840 | 0.02648 |
| random | primary | primary | random_forest | 1 | 1.0000 | 0.9697 | 1.0000 | 0.9846 | 0.00991 | 0.00954 | 0.02270 |
| random | primary | primary | hist_gradient_boosting | 1 | 0.9998 | 0.9746 | 1.0000 | 0.9871 | 0.00826 | 0.00739 | 0.02084 |
| random | primary | primary | isolation_forest | 1 | 0.6160 | 0.5786 | 0.0455 | 0.0844 | 0.01051 | 0.01060 | 0.01882 |
| time_blocked_gap120 | primary | primary | majority_class | 1 | 0.2009 | n/a | 0.0000 | 0.0000 | 0.00000 | 0.00000 | 0.00000 |
| time_blocked_gap120 | primary | primary | single_feature | 3 | 0.8825 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 | 0.00272 ± 0.00461 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | primary | primary | logistic_regression | 1 | 0.9713 | 0.9771 | 0.9779 | 0.9775 | 0.00576 | 0.00581 | 0.01558 |
| time_blocked_gap120 | primary | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9689 ± 0.0012 | 0.9997 ± 0.0000 | 0.9840 ± 0.0006 | 0.00807 ± 0.00032 | 0.00700 ± 0.00032 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | primary | primary | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9692 ± 0.0015 | 0.9998 ± 0.0000 | 0.9842 ± 0.0008 | 0.00800 ± 0.00041 | 0.00683 ± 0.00038 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | primary | primary | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3005 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |
| time_blocked_gap120 | protocol_zero_included | primary | logistic_regression | 1 | 0.9713 | 0.9789 | 0.9772 | 0.9780 | 0.00529 | 0.00533 | 0.01421 |
| time_blocked_gap120 | protocol_zero_included | primary | random_forest | 3 | 0.9999 ± 0.0000 | 0.9688 ± 0.0002 | 0.9996 ± 0.0000 | 0.9840 ± 0.0001 | 0.00809 ± 0.00005 | 0.00702 ± 0.00005 | 0.02092 ± 0.00013 |
| time_blocked_gap120 | protocol_zero_included | primary | hist_gradient_boosting | 3 | 0.9947 ± 0.0079 | 0.9686 ± 0.0012 | 0.9997 ± 0.0002 | 0.9839 ± 0.0007 | 0.00814 ± 0.00033 | 0.00713 ± 0.00022 | 0.02023 ± 0.00086 |

## Leave one family out

| Held-out family | Model | Seeds | Test attack flows | Confidence | Recall | Interval (first seed) | Recall, unseen patterns | PR-AUC | FPR overall | FPR true benign | FPR TCP |
|---|---|---|---|---|---|---|---|---|---|---|---|
| botnet | logistic_regression | 1 | 736 |  | 0.0000 | 0.000-0.005 | 0.0000 | 0.0058 | 0.00566 | 0.00567 | 0.01534 |
| botnet | random_forest | 3 | 736 |  | 0.1386 ± 0.1437 | 0.272-0.339 | 0.1386 ± 0.1437 | 0.0709 ± 0.0546 | 0.00798 ± 0.00010 | 0.00689 ± 0.00010 | 0.02094 ± 0.00027 |
| botnet | hist_gradient_boosting | 3 | 736 |  | 0.4769 ± 0.3789 | 0.659-0.725 | 0.4769 ± 0.3789 | 0.1020 ± 0.0161 | 0.00821 ± 0.00030 | 0.00708 ± 0.00026 | 0.02143 ± 0.00072 |
| botnet | isolation_forest | 3 | 736 |  | 0.0598 ± 0.0000 | 0.045-0.079 | 0.0598 ± 0.0000 | 0.0081 ± 0.0019 | 0.01090 ± 0.00077 | 0.01096 ± 0.00078 | 0.02310 ± 0.00229 |
| brute_force | logistic_regression | 1 | 6,933 |  | 0.0000 | 0.000-0.001 | 0.0000 | 0.0133 | 0.00390 | 0.00393 | 0.01043 |
| brute_force | random_forest | 3 | 6,933 |  | 0.5726 ± 0.0005 | 0.561-0.585 | 0.5726 ± 0.0005 | 0.4235 ± 0.0492 | 0.00789 ± 0.00016 | 0.00683 ± 0.00017 | 0.02042 ± 0.00006 |
| brute_force | hist_gradient_boosting | 3 | 6,933 |  | 0.0519 ± 0.0010 | 0.047-0.058 | 0.0519 ± 0.0010 | 0.3877 ± 0.0739 | 0.00807 ± 0.00009 | 0.00693 ± 0.00001 | 0.02108 ± 0.00030 |
| brute_force | isolation_forest | 3 | 6,933 |  | 0.0003 ± 0.0000 | 0.000-0.001 | 0.0003 ± 0.0000 | 0.0683 ± 0.0073 | 0.01043 ± 0.00022 | 0.01051 ± 0.00022 | 0.02016 ± 0.00088 |
| ddos | logistic_regression | 1 | 95,144 |  | 0.9997 | 1.000-1.000 | 0.9997 | 0.9643 | 0.00569 | 0.00574 | 0.01536 |
| ddos | random_forest | 3 | 95,144 |  | 1.0000 ± 0.0000 | 1.000-1.000 | 1.0000 ± 0.0000 | 0.9995 ± 0.0000 | 0.00804 ± 0.00006 | 0.00698 ± 0.00007 | 0.02119 ± 0.00022 |
| ddos | hist_gradient_boosting | 3 | 95,144 |  | 1.0000 ± 0.0000 | 1.000-1.000 | 1.0000 ± 0.0000 | 0.9978 ± 0.0019 | 0.00775 ± 0.00027 | 0.00657 ± 0.00025 | 0.02024 ± 0.00073 |
| ddos | isolation_forest | 3 | 95,144 |  | 0.0333 ± 0.0558 | 0.096-0.100 | 0.0333 ± 0.0558 | 0.7879 ± 0.0369 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |
| dos | logistic_regression | 1 | 171,634 |  | 0.0302 | 0.029-0.031 | 0.0302 | 0.6565 | 0.00547 | 0.00549 | 0.01430 |
| dos | random_forest | 3 | 171,634 |  | 0.9911 ± 0.0024 | 0.990-0.991 | 0.9911 ± 0.0024 | 0.9729 ± 0.0002 | 0.00831 ± 0.00045 | 0.00826 ± 0.00046 | 0.01963 ± 0.00084 |
| dos | hist_gradient_boosting | 3 | 171,634 |  | 0.7344 ± 0.0477 | 0.775-0.779 | 0.7344 ± 0.0477 | 0.9708 ± 0.0062 | 0.00764 ± 0.00034 | 0.00732 ± 0.00035 | 0.02002 ± 0.00118 |
| dos | isolation_forest | 3 | 171,634 |  | 0.0348 ± 0.0024 | 0.032-0.034 | 0.0348 ± 0.0024 | 0.8689 ± 0.0089 | 0.01079 ± 0.00035 | 0.01083 ± 0.00035 | 0.02199 ± 0.00104 |
| dos_and_ddos | logistic_regression | 1 | 266,778 |  | 0.0635 | 0.063-0.064 | 0.0635 | 0.7146 | 0.00615 | 0.00616 | 0.01555 |
| dos_and_ddos | random_forest | 3 | 266,778 |  | 0.9789 ± 0.0248 | 0.949-0.951 | 0.9789 ± 0.0248 | 0.9938 ± 0.0022 | 0.00797 ± 0.00011 | 0.00793 ± 0.00012 | 0.01869 ± 0.00036 |
| dos_and_ddos | hist_gradient_boosting | 3 | 266,778 |  | 0.9713 ± 0.0112 | 0.971-0.973 | 0.9713 ± 0.0112 | 0.9959 ± 0.0014 | 0.00806 ± 0.00038 | 0.00782 ± 0.00050 | 0.01733 ± 0.00057 |
| dos_and_ddos | isolation_forest | 3 | 266,778 |  | 0.0237 ± 0.0021 | 0.021-0.022 | 0.0237 ± 0.0021 | 0.9084 ± 0.0066 | 0.01079 ± 0.00035 | 0.01083 ± 0.00035 | 0.02199 ± 0.00104 |
| heartbleed | logistic_regression | 1 | 11 | LOW | 0.0000 | 0.000-0.259 | 0.0000 | 0.0000 | 0.00556 | 0.00560 | 0.01501 |
| heartbleed | random_forest | 3 | 11 | LOW | 1.0000 ± 0.0000 | 0.741-1.000 | 1.0000 ± 0.0000 | 0.0038 ± 0.0005 | 0.00822 ± 0.00013 | 0.00715 ± 0.00014 | 0.02160 ± 0.00040 |
| heartbleed | hist_gradient_boosting | 3 | 11 | LOW | 1.0000 ± 0.0000 | 0.741-1.000 | 1.0000 ± 0.0000 | 0.0100 ± 0.0039 | 0.00836 ± 0.00015 | 0.00719 ± 0.00028 | 0.02186 ± 0.00033 |
| heartbleed | isolation_forest | 3 | 11 | LOW | 1.0000 ± 0.0000 | 0.741-1.000 | 1.0000 ± 0.0000 | 0.1614 ± 0.0352 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |
| infiltration | logistic_regression | 1 | 36 | LOW | 0.0556 | 0.015-0.181 | 0.0556 | 0.0003 | 0.00537 | 0.00541 | 0.01447 |
| infiltration | random_forest | 3 | 36 | LOW | 0.8796 ± 0.0160 | 0.713-0.939 | 0.8796 ± 0.0160 | 0.0112 ± 0.0010 | 0.00783 ± 0.00013 | 0.00680 ± 0.00016 | 0.02038 ± 0.00044 |
| infiltration | hist_gradient_boosting | 3 | 36 | LOW | 0.5370 ± 0.0578 | 0.396-0.705 | 0.5370 ± 0.0578 | 0.0050 ± 0.0007 | 0.00780 ± 0.00034 | 0.00666 ± 0.00032 | 0.01994 ± 0.00056 |
| infiltration | isolation_forest | 3 | 36 | LOW | 0.5370 ± 0.0160 | 0.370-0.680 | 0.5370 ± 0.0160 | 0.0663 ± 0.0411 | 0.01076 ± 0.00077 | 0.01084 ± 0.00078 | 0.02124 ± 0.00282 |
| portscan | logistic_regression | 1 | 230,831 |  | 0.0020 | 0.002-0.002 | 0.0080 | 0.3843 | 0.00589 | 0.00594 | 0.01613 |
| portscan | random_forest | 3 | 230,831 |  | 0.9068 ± 0.0110 | 0.907-0.909 | 0.6372 ± 0.0415 | 0.9703 ± 0.0076 | 0.01076 ± 0.00031 | 0.00972 ± 0.00031 | 0.02916 ± 0.00097 |
| portscan | hist_gradient_boosting | 3 | 230,831 |  | 0.0030 ± 0.0001 | 0.003-0.003 | 0.0122 ± 0.0003 | 0.6661 ± 0.1517 | 0.01068 ± 0.00075 | 0.00965 ± 0.00075 | 0.02923 ± 0.00202 |
| portscan | isolation_forest | 3 | 230,831 |  | 0.0000 ± 0.0000 | 0.000-0.000 | 0.0000 ± 0.0000 | 0.6268 ± 0.0228 | 0.01086 ± 0.00048 | 0.01094 ± 0.00048 | 0.02194 ± 0.00168 |
| web_attack | logistic_regression | 1 | 104 |  | 0.0000 | 0.000-0.036 | 0.0000 | 0.0005 | 0.00612 | 0.00616 | 0.01658 |
| web_attack | random_forest | 3 | 104 |  | 0.5673 ± 0.2506 | 0.598-0.773 | 0.5673 ± 0.2506 | 0.0219 ± 0.0026 | 0.00800 ± 0.00017 | 0.00694 ± 0.00016 | 0.02076 ± 0.00015 |
| web_attack | hist_gradient_boosting | 3 | 104 |  | 0.0385 ± 0.0096 | 0.021-0.108 | 0.0385 ± 0.0096 | 0.0062 ± 0.0020 | 0.00805 ± 0.00024 | 0.00696 ± 0.00015 | 0.02057 ± 0.00081 |
| web_attack | isolation_forest | 3 | 104 |  | 0.1731 ± 0.0096 | 0.112-0.257 | 0.1731 ± 0.0096 | 0.0097 ± 0.0004 | 0.01084 ± 0.00095 | 0.01091 ± 0.00096 | 0.02217 ± 0.00316 |

## Portscan against benign flows

| Split | Features | Model | Seeds | Precision | Recall | F1 | TP | FN | FP | TN |
|---|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | no_timing | random_forest | 3 | 0.9588 ± 0.0011 | 0.9956 ± 0.0017 | 0.9769 ± 0.0004 | 158,372 | 692 | 6,802 | 285,516 |
| friday_calibrated | no_timing | hist_gradient_boosting | 3 | 0.9616 ± 0.0063 | 0.4947 ± 0.0003 | 0.6533 ± 0.0014 | 78,682 | 80,382 | 3,141 | 289,177 |
| friday_calibrated | primary | majority_class | 1 | n/a | 0.0000 | 0.0000 | 0 | 159,064 | 0 | 292,318 |
| friday_calibrated | primary | single_feature | 3 | 0.0341 ± 0.0000 | 0.0005 ± 0.0000 | 0.0010 ± 0.0000 | 84 | 158,980 | 2,376 | 289,942 |
| friday_calibrated | primary | logistic_regression | 1 | 0.9892 | 0.0109 | 0.0216 | 1,734 | 157,330 | 19 | 292,299 |
| friday_calibrated | primary | random_forest | 3 | 0.9558 ± 0.0030 | 1.0000 ± 0.0000 | 0.9774 ± 0.0016 | 159,057 | 7 | 7,351 | 284,967 |
| friday_calibrated | primary | hist_gradient_boosting | 3 | 0.9682 ± 0.0113 | 0.9990 ± 0.0012 | 0.9833 ± 0.0053 | 158,907 | 157 | 5,233 | 287,085 |
| friday_calibrated | primary | isolation_forest | 3 | 0.0010 ± 0.0012 | 0.0000 ± 0.0000 | 0.0001 ± 0.0001 | 4 | 159,060 | 4,105 | 288,213 |
| friday_calibrated | primary_no_protocol | logistic_regression | 1 | 0.9812 | 0.0036 | 0.0072 | 574 | 158,490 | 11 | 292,307 |
| friday_calibrated | primary_no_protocol | random_forest | 3 | 0.9559 ± 0.0013 | 1.0000 ± 0.0000 | 0.9774 ± 0.0007 | 159,057 | 7 | 7,345 | 284,973 |
| friday_calibrated | primary_no_protocol | hist_gradient_boosting | 3 | 0.9732 ± 0.0103 | 0.9989 ± 0.0010 | 0.9859 ± 0.0053 | 158,888 | 176 | 4,383 | 287,935 |
| friday_calibrated | strict | random_forest | 3 | 0.9586 ± 0.0011 | 1.0000 ± 0.0000 | 0.9788 ± 0.0006 | 159,056 | 8 | 6,878 | 285,440 |
| friday_calibrated | strict | hist_gradient_boosting | 3 | 0.9733 ± 0.0074 | 0.9971 ± 0.0042 | 0.9851 ± 0.0049 | 158,610 | 454 | 4,348 | 287,970 |
| friday_calibrated | timing_only | random_forest | 3 | 0.9815 ± 0.0069 | 0.9998 ± 0.0001 | 0.9905 ± 0.0035 | 159,026 | 38 | 3,000 | 289,318 |
| friday_calibrated | timing_only | hist_gradient_boosting | 3 | 0.9818 ± 0.0023 | 0.9985 ± 0.0014 | 0.9900 ± 0.0015 | 158,819 | 245 | 2,948 | 289,370 |
| friday_calibrated | with_destination_port | random_forest | 3 | 0.9585 ± 0.0043 | 1.0000 ± 0.0000 | 0.9788 ± 0.0022 | 159,058 | 6 | 6,894 | 285,424 |
| friday_calibrated | with_destination_port | hist_gradient_boosting | 3 | 0.9612 ± 0.0014 | 0.9999 ± 0.0001 | 0.9802 ± 0.0007 | 159,043 | 21 | 6,417 | 285,901 |
| friday_holdout | no_timing | random_forest | 3 | 0.0821 ± 0.0634 | 0.0021 ± 0.0019 | 0.0041 ± 0.0036 | 336 | 158,728 | 3,552 | 288,766 |
| friday_holdout | no_timing | hist_gradient_boosting | 3 | 0.0456 ± 0.0043 | 0.0008 ± 0.0001 | 0.0016 ± 0.0003 | 128 | 158,936 | 2,679 | 289,639 |
| friday_holdout | primary | majority_class | 1 | n/a | 0.0000 | 0.0000 | 0 | 159,064 | 0 | 292,318 |
| friday_holdout | primary | single_feature | 3 | 0.0771 ± 0.0000 | 0.0002 ± 0.0000 | 0.0005 ± 0.0000 | 37 | 159,027 | 443 | 291,875 |
| friday_holdout | primary | logistic_regression | 1 | 0.0365 | 0.0005 | 0.0010 | 84 | 158,980 | 2,218 | 290,100 |
| friday_holdout | primary | random_forest | 3 | 0.9681 ± 0.0082 | 0.9984 ± 0.0014 | 0.9830 ± 0.0048 | 158,815 | 249 | 5,246 | 287,072 |
| friday_holdout | primary | hist_gradient_boosting | 3 | 0.9446 ± 0.0150 | 0.4775 ± 0.0488 | 0.6330 ± 0.0409 | 75,957 | 83,107 | 4,552 | 287,766 |
| friday_holdout | primary | isolation_forest | 3 | 0.0005 ± 0.0007 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 2 | 159,062 | 3,678 | 288,640 |
| friday_holdout | primary_no_protocol | logistic_regression | 1 | 0.0389 | 0.0005 | 0.0010 | 84 | 158,980 | 2,078 | 290,240 |
| friday_holdout | primary_no_protocol | random_forest | 3 | 0.9737 ± 0.0078 | 0.9966 ± 0.0030 | 0.9850 ± 0.0026 | 158,525 | 539 | 4,285 | 288,033 |
| friday_holdout | primary_no_protocol | hist_gradient_boosting | 3 | 0.9446 ± 0.0150 | 0.4775 ± 0.0488 | 0.6330 ± 0.0409 | 75,957 | 83,107 | 4,552 | 287,766 |
| friday_holdout | strict | random_forest | 3 | 0.9691 ± 0.0057 | 0.9980 ± 0.0009 | 0.9834 ± 0.0029 | 158,751 | 313 | 5,061 | 287,257 |
| friday_holdout | strict | hist_gradient_boosting | 3 | 0.0377 ± 0.0012 | 0.0009 ± 0.0001 | 0.0017 ± 0.0001 | 142 | 158,922 | 3,614 | 288,704 |
| friday_holdout | timing_only | random_forest | 3 | 0.9779 ± 0.0212 | 0.6829 ± 0.4497 | 0.7371 ± 0.3954 | 108,628 | 50,436 | 1,422 | 290,896 |
| friday_holdout | timing_only | hist_gradient_boosting | 3 | 0.0403 ± 0.0060 | 0.0009 ± 0.0001 | 0.0017 ± 0.0003 | 142 | 158,922 | 3,378 | 288,940 |
| friday_holdout | with_destination_port | random_forest | 3 | 0.9663 ± 0.0163 | 0.9996 ± 0.0003 | 0.9826 ± 0.0083 | 159,006 | 58 | 5,582 | 286,736 |
| friday_holdout | with_destination_port | hist_gradient_boosting | 3 | 0.3538 ± 0.1902 | 0.0054 ± 0.0040 | 0.0106 ± 0.0079 | 853 | 158,211 | 1,436 | 290,882 |
| random | primary | majority_class | 1 | n/a | 0.0000 | 0.0000 | 0 | 31,813 | 0 | 318,608 |
| random | primary | single_feature | 1 | 0.2432 | 0.0003 | 0.0006 | 9 | 31,804 | 28 | 318,580 |
| random | primary | logistic_regression | 1 | 0.9096 | 0.9994 | 0.9524 | 31,794 | 19 | 3,160 | 315,448 |
| random | primary | random_forest | 1 | 0.9097 | 1.0000 | 0.9527 | 31,813 | 0 | 3,156 | 315,452 |
| random | primary | hist_gradient_boosting | 1 | 0.9236 | 1.0000 | 0.9603 | 31,813 | 0 | 2,633 | 315,975 |
| random | primary | isolation_forest | 1 | 0.0000 | 0.0000 | 0.0000 | 0 | 31,813 | 3,350 | 315,258 |
| time_blocked_gap120 | no_timing | random_forest | 3 | 0.8938 ± 0.0041 | 0.9997 ± 0.0000 | 0.9438 ± 0.0023 | 20,063 | 6 | 2,384 | 328,000 |
| time_blocked_gap120 | no_timing | hist_gradient_boosting | 3 | 0.8954 ± 0.0035 | 0.9997 ± 0.0000 | 0.9447 ± 0.0019 | 20,063 | 6 | 2,344 | 328,040 |
| time_blocked_gap120 | primary | majority_class | 1 | n/a | 0.0000 | 0.0000 | 0 | 20,069 | 0 | 330,384 |
| time_blocked_gap120 | primary | single_feature | 3 | 0.4353 ± 0.3596 | 0.0021 ± 0.0005 | 0.0040 ± 0.0007 | 42 | 20,027 | 892 | 329,492 |
| time_blocked_gap120 | primary | logistic_regression | 1 | 0.9130 | 0.9956 | 0.9525 | 19,981 | 88 | 1,904 | 328,480 |
| time_blocked_gap120 | primary | random_forest | 3 | 0.8828 ± 0.0041 | 0.9998 ± 0.0001 | 0.9376 ± 0.0023 | 20,064 | 5 | 2,665 | 327,719 |
| time_blocked_gap120 | primary | hist_gradient_boosting | 3 | 0.8836 ± 0.0053 | 0.9996 ± 0.0000 | 0.9380 ± 0.0030 | 20,060 | 9 | 2,642 | 327,742 |
| time_blocked_gap120 | primary | isolation_forest | 3 | 0.0005 ± 0.0008 | 0.0001 ± 0.0001 | 0.0001 ± 0.0002 | 2 | 20,067 | 3,588 | 326,796 |
| time_blocked_gap120 | primary_no_protocol | logistic_regression | 1 | 0.9138 | 0.9947 | 0.9525 | 19,962 | 107 | 1,883 | 328,501 |
| time_blocked_gap120 | primary_no_protocol | random_forest | 3 | 0.8826 ± 0.0029 | 0.9997 ± 0.0000 | 0.9375 ± 0.0016 | 20,064 | 5 | 2,668 | 327,716 |
| time_blocked_gap120 | primary_no_protocol | hist_gradient_boosting | 3 | 0.8857 ± 0.0092 | 0.9995 ± 0.0000 | 0.9392 ± 0.0052 | 20,060 | 9 | 2,589 | 327,795 |
| time_blocked_gap120 | strict | random_forest | 3 | 0.8857 ± 0.0010 | 0.9997 ± 0.0000 | 0.9393 ± 0.0005 | 20,064 | 5 | 2,588 | 327,796 |
| time_blocked_gap120 | strict | hist_gradient_boosting | 3 | 0.8801 ± 0.0063 | 0.9997 ± 0.0000 | 0.9361 ± 0.0036 | 20,062 | 7 | 2,735 | 327,649 |
| time_blocked_gap120 | timing_only | random_forest | 3 | 0.8765 ± 0.0013 | 0.9994 ± 0.0000 | 0.9339 ± 0.0007 | 20,056 | 13 | 2,826 | 327,558 |
| time_blocked_gap120 | timing_only | hist_gradient_boosting | 3 | 0.8785 ± 0.0010 | 0.9992 ± 0.0006 | 0.9349 ± 0.0008 | 20,052 | 17 | 2,773 | 327,611 |
| time_blocked_gap120 | with_destination_port | random_forest | 3 | 0.8793 ± 0.0016 | 0.9998 ± 0.0001 | 0.9357 ± 0.0009 | 20,065 | 4 | 2,755 | 327,629 |
| time_blocked_gap120 | with_destination_port | hist_gradient_boosting | 3 | 0.8794 ± 0.0042 | 0.9999 ± 0.0000 | 0.9358 ± 0.0024 | 20,067 | 2 | 2,753 | 327,631 |

## Infiltration - Portscan against benign flows

| Split | Features | Model | Seeds | Precision | Recall | F1 | TP | FN | FP | TN |
|---|---|---|---|---|---|---|---|---|---|---|
| random | primary | majority_class | 1 | n/a | 0.0000 | 0.0000 | 0 | 14,353 | 0 | 318,608 |
| random | primary | single_feature | 1 | 0.0000 | 0.0000 | 0.0000 | 0 | 14,353 | 28 | 318,580 |
| random | primary | logistic_regression | 1 | 0.8178 | 0.9880 | 0.8949 | 14,181 | 172 | 3,160 | 315,448 |
| random | primary | random_forest | 1 | 0.8197 | 1.0000 | 0.9009 | 14,353 | 0 | 3,156 | 315,452 |
| random | primary | hist_gradient_boosting | 1 | 0.8450 | 0.9999 | 0.9159 | 14,351 | 2 | 2,633 | 315,975 |
| random | primary | isolation_forest | 1 | 0.0000 | 0.0000 | 0.0000 | 0 | 14,353 | 3,350 | 315,258 |
| time_blocked_gap120 | no_timing | random_forest | 3 | 0.8721 ± 0.0048 | 1.0000 ± 0.0000 | 0.9317 ± 0.0027 | 16,244 | 0 | 2,384 | 328,000 |
| time_blocked_gap120 | no_timing | hist_gradient_boosting | 3 | 0.8739 ± 0.0041 | 0.9997 ± 0.0003 | 0.9325 ± 0.0023 | 16,239 | 5 | 2,344 | 328,040 |
| time_blocked_gap120 | primary | majority_class | 1 | n/a | 0.0000 | 0.0000 | 0 | 16,244 | 0 | 330,384 |
| time_blocked_gap120 | primary | single_feature | 3 | 0.0003 ± 0.0004 | 0.0000 ± 0.0001 | 0.0001 ± 0.0001 | 1 | 16,243 | 892 | 329,492 |
| time_blocked_gap120 | primary | logistic_regression | 1 | 0.8938 | 0.9869 | 0.9381 | 16,032 | 212 | 1,904 | 328,480 |
| time_blocked_gap120 | primary | random_forest | 3 | 0.8591 ± 0.0047 | 1.0000 ± 0.0000 | 0.9242 ± 0.0027 | 16,244 | 0 | 2,665 | 327,719 |
| time_blocked_gap120 | primary | hist_gradient_boosting | 3 | 0.8601 ± 0.0062 | 0.9999 ± 0.0000 | 0.9247 ± 0.0036 | 16,242 | 2 | 2,642 | 327,742 |
| time_blocked_gap120 | primary | isolation_forest | 3 | 0.0001 ± 0.0002 | 0.0000 ± 0.0000 | 0.0000 ± 0.0001 | 0 | 16,244 | 3,588 | 326,796 |
| time_blocked_gap120 | primary_no_protocol | logistic_regression | 1 | 0.8950 | 0.9885 | 0.9395 | 16,058 | 186 | 1,883 | 328,501 |
| time_blocked_gap120 | primary_no_protocol | random_forest | 3 | 0.8589 ± 0.0034 | 1.0000 ± 0.0000 | 0.9241 ± 0.0020 | 16,244 | 0 | 2,668 | 327,716 |
| time_blocked_gap120 | primary_no_protocol | hist_gradient_boosting | 3 | 0.8626 ± 0.0108 | 0.9999 ± 0.0001 | 0.9261 ± 0.0063 | 16,242 | 2 | 2,589 | 327,795 |
| time_blocked_gap120 | strict | random_forest | 3 | 0.8626 ± 0.0012 | 1.0000 ± 0.0000 | 0.9262 ± 0.0007 | 16,244 | 0 | 2,588 | 327,796 |
| time_blocked_gap120 | strict | hist_gradient_boosting | 3 | 0.8559 ± 0.0074 | 0.9997 ± 0.0001 | 0.9222 ± 0.0043 | 16,238 | 6 | 2,735 | 327,649 |
| time_blocked_gap120 | timing_only | random_forest | 3 | 0.8516 ± 0.0015 | 0.9983 ± 0.0001 | 0.9191 ± 0.0009 | 16,216 | 28 | 2,826 | 327,558 |
| time_blocked_gap120 | timing_only | hist_gradient_boosting | 3 | 0.8540 ± 0.0012 | 0.9985 ± 0.0003 | 0.9206 ± 0.0007 | 16,219 | 25 | 2,773 | 327,611 |
| time_blocked_gap120 | with_destination_port | random_forest | 3 | 0.8550 ± 0.0019 | 1.0000 ± 0.0000 | 0.9218 ± 0.0011 | 16,244 | 0 | 2,755 | 327,629 |
| time_blocked_gap120 | with_destination_port | hist_gradient_boosting | 3 | 0.8551 ± 0.0048 | 0.9998 ± 0.0001 | 0.9218 ± 0.0028 | 16,241 | 3 | 2,753 | 327,631 |

## Analyses

**Portscan reconciliation**

Exposure: `{'training_days': ['monday', 'tuesday', 'wednesday'], 'portscan_labelled_training_flows': 0, 'infiltration_portscan_training_flows': 0}`

Pattern exposure: `{'scan_flows_matching_training_attack_pattern': 0, 'scan_flows_matching_training_benign_pattern': 79860, 'scan_flows_with_unseen_pattern': 79204}`

| Model | Threshold | Median score | Recall | Flagged, unseen patterns |
|---|---|---|---|---|
| random_forest__seed42 | 0.02361 | 0.1314 | 0.9994 | 79,126 of 79,204 |
| random_forest__seed43 | 0.01000 | 0.0704 | 0.9991 | 79,066 of 79,204 |
| random_forest__seed44 | 0.01174 | 0.1081 | 0.9968 | 78,700 of 79,204 |
| hist_gradient_boosting__seed42 | 0.00000 | 0.0000 | 0.5064 | 692 of 79,204 |
| hist_gradient_boosting__seed43 | 0.00000 | 0.0000 | 0.5050 | 726 of 79,204 |
| hist_gradient_boosting__seed44 | 0.00000 | 0.0000 | 0.4212 | 667 of 79,204 |

**Stretching Portscan timing (recall by factor)**

| Split and model | x1 | x10 | x100 | x1000 |
|---|---|---|---|---|
| friday_calibrated__random_forest | 1.0000 | 1.0000 | 0.9936 | 0.5206 |
| friday_calibrated__hist_gradient_boosting | 0.9998 | 0.6180 | 0.0701 | 0.0038 |
| friday_holdout__random_forest | 0.9994 | 0.4312 | 0.0107 | 0.0042 |
| friday_holdout__hist_gradient_boosting | 0.5064 | 0.5025 | 0.0218 | 0.0028 |

**Threshold spread across seeds**

`{'random_forest': [0.018912976645666883, 0.01928335804898585, 0.020728956517284996], 'hist_gradient_boosting': [2.5853225082851782e-05, 4.749982816209318e-05, 6.761318411119998e-05], 'isolation_forest': [0.5084511109034999, 0.5211682280602077, 0.5215454045406136]}`

**Attempted probe (flagged share by category)**

| Split, scenario, model | Category | Flows | Flagged |
|---|---|---|---|
| friday_calibrated__primary__random_forest | 1 | 4,067 | 0.959 |
| friday_calibrated__primary__hist_gradient_boosting | 1 | 4,067 | 0.957 |
| friday_calibrated__attempted_excluded__random_forest | 1 | 4,067 | 0.959 |
| friday_calibrated__attempted_excluded__hist_gradient_boosting | 1 | 4,067 | 0.931 |
| time_blocked_gap120__primary__random_forest | 0 | 950 | 0.384 |
| time_blocked_gap120__primary__random_forest | 1 | 833 | 0.002 |
| time_blocked_gap120__primary__random_forest | 2 | 3 | 0.333 |
| time_blocked_gap120__primary__random_forest | 4 | 13 | 0.000 |
| time_blocked_gap120__primary__random_forest | 6 | 799 | 0.001 |
| time_blocked_gap120__primary__hist_gradient_boosting | 0 | 950 | 0.377 |
| time_blocked_gap120__primary__hist_gradient_boosting | 1 | 833 | 0.047 |
| time_blocked_gap120__primary__hist_gradient_boosting | 2 | 3 | 0.333 |
| time_blocked_gap120__primary__hist_gradient_boosting | 4 | 13 | 0.923 |
| time_blocked_gap120__primary__hist_gradient_boosting | 6 | 799 | 0.000 |
| time_blocked_gap120__attempted_excluded__random_forest | 0 | 950 | 1.000 |
| time_blocked_gap120__attempted_excluded__random_forest | 1 | 833 | 0.798 |
| time_blocked_gap120__attempted_excluded__random_forest | 2 | 3 | 0.333 |
| time_blocked_gap120__attempted_excluded__random_forest | 4 | 13 | 0.615 |
| time_blocked_gap120__attempted_excluded__random_forest | 6 | 799 | 0.005 |
| time_blocked_gap120__attempted_excluded__hist_gradient_boosting | 0 | 950 | 0.931 |
| time_blocked_gap120__attempted_excluded__hist_gradient_boosting | 1 | 833 | 0.427 |
| time_blocked_gap120__attempted_excluded__hist_gradient_boosting | 2 | 3 | 1.000 |
| time_blocked_gap120__attempted_excluded__hist_gradient_boosting | 4 | 13 | 0.846 |
| time_blocked_gap120__attempted_excluded__hist_gradient_boosting | 6 | 799 | 0.005 |

**True-benign FPR by Friday hour (UTC)**

| Hour | Benign flows | random_forest | hist_gradient_boosting | logistic_regression |
|---|---|---|---|---|
| 11 | 2 | 0.00000 | 0.00000 | 0.00000 |
| 12 | 37,841 | 0.01216 | 0.01028 | 0.00005 |
| 13 | 53,962 | 0.00919 | 0.00878 | 0.00004 |
| 14 | 41,298 | 0.00973 | 0.00787 | 0.00019 |
| 15 | 10,126 | 0.00958 | 0.00820 | 0.00000 |
| 16 | 31,767 | 0.00778 | 0.00667 | 0.00000 |
| 17 | 39,454 | 0.01906 | 0.01675 | 0.00010 |
| 18 | 41,697 | 0.01319 | 0.01024 | 0.00000 |
| 19 | 31,078 | 0.02368 | 0.01358 | 0.00010 |
| 20 | 1,026 | 0.01657 | 0.01657 | 0.00000 |

**SHAP: timing share of attribution, and top features**

SHAP version: 0.54.1.

| Model | Group | Rows | Timing share | Top features |
|---|---|---|---|---|
| friday_calibrated__hist_gradient_boosting | Portscan | 400 | 0.386 | Bwd Packet Length Min, Bwd Packet Length Mean, Fwd IAT Mean, Fwd IAT Min |
| friday_calibrated__hist_gradient_boosting | DDoS | 400 | 0.170 | Bwd Packet Length Min, Packet Length Min, Fwd Packet Length Max, Bwd Packet Length Std |
| friday_calibrated__hist_gradient_boosting | Botnet | 400 | 0.366 | Fwd IAT Mean, Bwd Packet Length Std, Bwd Packet Length Max, Bwd IAT Min |
| friday_calibrated__hist_gradient_boosting | Benign | 400 | 0.487 | Bwd Packet Length Min, Fwd IAT Min, Bwd IAT Min, Fwd IAT Mean |
| friday_calibrated__hist_gradient_boosting | Lookalike benign | 400 | 0.577 | Fwd IAT Min, Fwd IAT Mean, Total Length of Fwd Packet, Bwd Packet Length Min |
| friday_calibrated__random_forest | Portscan | 400 | 0.389 | Flow Duration, Flow IAT Max, Bwd Packet Length Max, Flow IAT Mean |
| friday_calibrated__random_forest | DDoS | 400 | 0.153 | Bwd Packet Length Std, Packet Length Std, Bwd Packet Length Mean, Subflow Bwd Bytes |
| friday_calibrated__random_forest | Botnet | 400 | 0.170 | Bwd Packet Length Mean, Bwd Packet Length Std, Total Length of Bwd Packet, Packet Length Std |
| friday_calibrated__random_forest | Benign | 400 | 0.152 | Bwd Packet Length Mean, Bwd Packet Length Std, SYN Flag Count, Total Length of Bwd Packet |
| friday_calibrated__random_forest | Lookalike benign | 400 | 0.183 | Bwd Packet Length Mean, Bwd Packet Length Std, Total Length of Bwd Packet, SYN Flag Count |
| friday_holdout__hist_gradient_boosting | Portscan | 400 | 0.166 | Bwd Packet Length Std, Fwd Seg Size Min, Fwd PSH Flags, Bwd Init Win Bytes |
| friday_holdout__hist_gradient_boosting | DDoS | 400 | 0.040 | Bwd Packet Length Std, Packet Length Variance, Bwd Init Win Bytes, Fwd Packet Length Max |
| friday_holdout__hist_gradient_boosting | Botnet | 400 | 0.160 | Bwd Packet Length Std, Bwd Init Win Bytes, Fwd PSH Flags, Packet Length Variance |
| friday_holdout__hist_gradient_boosting | Benign | 400 | 0.115 | Bwd Packet Length Std, Bwd Init Win Bytes, Fwd PSH Flags, Packet Length Variance |
| friday_holdout__hist_gradient_boosting | Lookalike benign | 400 | 0.089 | Bwd Packet Length Std, Fwd PSH Flags, Bwd Init Win Bytes, Packet Length Variance |
| friday_holdout__random_forest | Portscan | 400 | 0.187 | Bwd Packet Length Std, Bwd Packet Length Mean, Flow Duration, Packet Length Std |
| friday_holdout__random_forest | DDoS | 400 | 0.060 | Fwd Packet Length Max, Bwd Packet Length Std, Packet Length Variance, Fwd Packet Length Std |
| friday_holdout__random_forest | Botnet | 400 | 0.097 | Bwd Packet Length Mean, Bwd Packet Length Std, Subflow Bwd Bytes, Packet Length Max |
| friday_holdout__random_forest | Benign | 400 | 0.082 | Bwd Packet Length Mean, Bwd Packet Length Std, Subflow Bwd Bytes, Packet Length Std |
| friday_holdout__random_forest | Lookalike benign | 400 | 0.068 | Bwd Packet Length Mean, Bwd Packet Length Std, Packet Length Max, Subflow Bwd Bytes |
