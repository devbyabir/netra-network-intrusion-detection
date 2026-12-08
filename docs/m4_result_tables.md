# Milestone 4 Result Tables

**Generated file: do not edit.** Created by `python -m nids.models.run --stage report`.

Results: 78 evaluations. Mean ± standard deviation across seeds.

`LOW` marks fewer than 100 evaluation flows. Treat those rates as indicative only.

## Selected settings (validation only)

| Task | Split | Model | Metric | Validation scores | Chosen |
|---|---|---|---|---|---|
| binary | friday_holdout | hist_gradient_boosting | pr_auc | 0.3281; 0.2915 | {'max_iter': 100, 'max_leaf_nodes': 31} |
| binary | friday_holdout | isolation_forest | pr_auc | 0.3548; 0.4315 | {'max_samples': 4096} |
| binary | friday_holdout | logistic_regression | pr_auc | 0.1594; 0.1531 | {'max_iter': 200, 'C': 0.01} |
| binary | friday_holdout | majority_class | pr_auc | 0.1988 | {} |
| binary | friday_holdout | random_forest | pr_auc | 0.8290; 0.8469 | {'max_samples': 0.25, 'max_depth': 20} |
| binary | friday_holdout | single_feature | pr_auc | 0.2659 | {} |
| binary | random | hist_gradient_boosting | pr_auc | 0.9997; 0.9996 | {'max_iter': 100, 'max_leaf_nodes': 31} |
| binary | random | isolation_forest | pr_auc | 0.4904; 0.6199 | {'max_samples': 4096} |
| binary | random | logistic_regression | pr_auc | 0.9942; 0.9969 | {'max_iter': 200, 'C': 1.0} |
| binary | random | majority_class | pr_auc | 0.2409 | {} |
| binary | random | random_forest | pr_auc | 1.0000; 1.0000 | {'max_samples': 0.25, 'max_depth': 20} |
| binary | random | single_feature | pr_auc | 0.9094 | {} |
| binary | time_blocked_gap120 | hist_gradient_boosting | pr_auc | 0.9987; 0.9980 | {'max_iter': 100, 'max_leaf_nodes': 31} |
| binary | time_blocked_gap120 | isolation_forest | pr_auc | 0.4456; 0.6165 | {'max_samples': 4096} |
| binary | time_blocked_gap120 | logistic_regression | pr_auc | 0.9141; 0.9324 | {'max_iter': 200, 'C': 1.0} |
| binary | time_blocked_gap120 | majority_class | pr_auc | 0.1913 | {} |
| binary | time_blocked_gap120 | random_forest | pr_auc | 1.0000; 1.0000 | {'max_samples': 0.25, 'max_depth': 20} |
| binary | time_blocked_gap120 | single_feature | pr_auc | 0.8885 | {} |
| multiclass | time_blocked_gap120 | hist_gradient_boosting | macro_f1 | 0.9928; 0.9928 | {'max_iter': 100, 'max_leaf_nodes': 31} |
| multiclass | time_blocked_gap120 | logistic_regression | macro_f1 | 0.8040; 0.8876 | {'max_iter': 200, 'C': 1.0} |
| multiclass | time_blocked_gap120 | majority_class | macro_f1 | 0.0813 | {} |
| multiclass | time_blocked_gap120 | random_forest | macro_f1 | 0.9075; 0.9075 | {'max_samples': 0.25, 'max_depth': 12} |
| multiclass | time_blocked_gap120 | single_feature | macro_f1 | 0.3219 | {} |

## Fit details

| Task | Split | Model | Fit | Seed | Details |
|---|---|---|---|---|---|
| binary | friday_holdout | logistic_regression | refit | 42 | {'iterations': 129, 'converged': True} |
| binary | friday_holdout | logistic_regression | refit | 43 | {'iterations': 129, 'converged': True} |
| binary | friday_holdout | logistic_regression | refit | 44 | {'iterations': 129, 'converged': True} |
| binary | friday_holdout | logistic_regression | train | 42 | {'iterations': 112, 'converged': True} |
| binary | friday_holdout | logistic_regression | train | 43 | {'iterations': 112, 'converged': True} |
| binary | friday_holdout | logistic_regression | train | 44 | {'iterations': 112, 'converged': True} |
| binary | friday_holdout | single_feature | refit | 42 | {'selected_feature': 'Bwd Packet Length Mean', 'selection_score': 0.9500437582338472} |
| binary | friday_holdout | single_feature | refit | 43 | {'selected_feature': 'Bwd Packet Length Mean', 'selection_score': 0.9494757951075095} |
| binary | friday_holdout | single_feature | refit | 44 | {'selected_feature': 'Bwd Packet Length Mean', 'selection_score': 0.9494735280338658} |
| binary | friday_holdout | single_feature | train | 42 | {'selected_feature': 'Bwd Init Win Bytes', 'selection_score': 0.9747834285873154} |
| binary | friday_holdout | single_feature | train | 43 | {'selected_feature': 'Bwd Init Win Bytes', 'selection_score': 0.9735498846707595} |
| binary | friday_holdout | single_feature | train | 44 | {'selected_feature': 'Bwd Init Win Bytes', 'selection_score': 0.973847139402703} |
| binary | random | logistic_regression | train | 42 | {'iterations': 200, 'converged': False} |
| binary | random | single_feature | train | 42 | {'selected_feature': 'Total Length of Bwd Packet', 'selection_score': 0.9562781967916432} |
| binary | time_blocked_gap120 | logistic_regression | train | 42 | {'iterations': 200, 'converged': False} |
| binary | time_blocked_gap120 | logistic_regression | train | 43 | {'iterations': 200, 'converged': False} |
| binary | time_blocked_gap120 | logistic_regression | train | 44 | {'iterations': 200, 'converged': False} |
| binary | time_blocked_gap120 | single_feature | train | 42 | {'selected_feature': 'Total Length of Bwd Packet', 'selection_score': 0.9575417996950066} |
| binary | time_blocked_gap120 | single_feature | train | 43 | {'selected_feature': 'Bwd Packet Length Mean', 'selection_score': 0.9571029892433245} |
| binary | time_blocked_gap120 | single_feature | train | 44 | {'selected_feature': 'Total Length of Bwd Packet', 'selection_score': 0.9570985856348978} |
| multiclass | time_blocked_gap120 | logistic_regression | train | 42 | {'iterations': 200, 'converged': False} |
| multiclass | time_blocked_gap120 | logistic_regression | train | 43 | {'iterations': 200, 'converged': False} |
| multiclass | time_blocked_gap120 | logistic_regression | train | 44 | {'iterations': 200, 'converged': False} |
| multiclass | time_blocked_gap120 | single_feature | train | 42 | {'selected_feature': 'Fwd Header Length', 'selection_score': 0.8400071368853502} |
| multiclass | time_blocked_gap120 | single_feature | train | 43 | {'selected_feature': 'Bwd Header Length', 'selection_score': 0.8298150800598824} |
| multiclass | time_blocked_gap120 | single_feature | train | 44 | {'selected_feature': 'Fwd Header Length', 'selection_score': 0.8494081921332135} |

## Binary results at the primary budget (`fpr_0.01`), all flows

| Split | Fit | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 3 | 0.4659 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | single_feature | 3 | 0.9447 ± 0.0000 | 0.9191 ± 0.0000 | 0.9966 ± 0.0000 | 0.9563 ± 0.0000 | 0.07652 ± 0.00000 |
| friday_holdout | refit | logistic_regression | 3 | 0.9978 ± 0.0000 | 0.9730 ± 0.0000 | 0.9943 ± 0.0000 | 0.9835 ± 0.0000 | 0.02406 ± 0.00000 |
| friday_holdout | refit | random_forest | 3 | 0.9998 ± 0.0003 | 0.9681 ± 0.0067 | 0.9991 ± 0.0013 | 0.9833 ± 0.0035 | 0.02877 ± 0.00619 |
| friday_holdout | refit | hist_gradient_boosting | 3 | 0.9995 ± 0.0002 | 0.8625 ± 0.0259 | 0.9993 ± 0.0011 | 0.9257 ± 0.0146 | 0.13961 ± 0.03065 |
| friday_holdout | refit | isolation_forest | 3 | 0.7640 ± 0.0201 | 0.0988 ± 0.0557 | 0.0017 ± 0.0010 | 0.0033 ± 0.0019 | 0.01297 ± 0.00074 |
| friday_holdout | train | majority_class | 3 | 0.4659 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 |
| friday_holdout | train | logistic_regression | 3 | 0.7326 ± 0.0000 | 0.9713 ± 0.0000 | 0.3735 ± 0.0000 | 0.5395 ± 0.0000 | 0.00963 ± 0.00000 |
| friday_holdout | train | random_forest | 3 | 0.9973 ± 0.0006 | 0.9798 ± 0.0052 | 0.9963 ± 0.0009 | 0.9880 ± 0.0030 | 0.01795 ± 0.00471 |
| friday_holdout | train | hist_gradient_boosting | 3 | 0.9751 ± 0.0045 | 0.9716 ± 0.0010 | 0.6894 ± 0.0001 | 0.8065 ± 0.0003 | 0.01760 ± 0.00061 |
| friday_holdout | train | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01258 ± 0.00031 |
| random | train | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 |
| random | train | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 |
| random | train | logistic_regression | 1 | 0.9973 | 0.9700 | 0.9925 | 0.9811 | 0.00973 |
| random | train | random_forest | 1 | 1.0000 | 0.9697 | 1.0000 | 0.9846 | 0.00991 |
| random | train | hist_gradient_boosting | 1 | 0.9998 | 0.9746 | 1.0000 | 0.9871 | 0.00826 |
| random | train | isolation_forest | 1 | 0.6160 | 0.5786 | 0.0455 | 0.0844 | 0.01051 |
| time_blocked_gap0 | train | hist_gradient_boosting | 1 | 1.0000 | 0.9771 | 0.9999 | 0.9883 | 0.00745 |
| time_blocked_gap120 | train | majority_class | 3 | 0.2009 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| time_blocked_gap120 | train | single_feature | 3 | 0.8825 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 |
| time_blocked_gap120 | train | logistic_regression | 3 | 0.9711 ± 0.0000 | 0.9785 ± 0.0000 | 0.9753 ± 0.0000 | 0.9769 ± 0.0000 | 0.00538 ± 0.00000 |
| time_blocked_gap120 | train | random_forest | 3 | 0.9999 ± 0.0000 | 0.9689 ± 0.0012 | 0.9997 ± 0.0000 | 0.9840 ± 0.0006 | 0.00807 ± 0.00032 |
| time_blocked_gap120 | train | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9692 ± 0.0015 | 0.9998 ± 0.0000 | 0.9842 ± 0.0008 | 0.00800 ± 0.00041 |
| time_blocked_gap120 | train | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3005 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 |
| time_blocked_gap300 | train | hist_gradient_boosting | 1 | 0.9999 | 0.9523 | 0.9999 | 0.9755 | 0.00777 |
| time_blocked_gap600 | train | hist_gradient_boosting | 1 | 0.9937 | 0.8790 | 0.9992 | 0.9353 | 0.00815 |

## Binary results, TCP flows only

| Split | Fit | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 3 | 0.7112 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | single_feature | 3 | 0.9503 ± 0.0000 | 0.9268 ± 0.0000 | 0.9966 ± 0.0000 | 0.9604 ± 0.0000 | 0.19382 ± 0.00000 |
| friday_holdout | refit | logistic_regression | 3 | 0.9980 ± 0.0000 | 0.9730 ± 0.0000 | 0.9943 ± 0.0000 | 0.9836 ± 0.0000 | 0.06788 ± 0.00000 |
| friday_holdout | refit | random_forest | 3 | 0.9998 ± 0.0002 | 0.9706 ± 0.0052 | 0.9991 ± 0.0013 | 0.9846 ± 0.0029 | 0.07468 ± 0.01360 |
| friday_holdout | refit | hist_gradient_boosting | 3 | 0.9997 ± 0.0002 | 0.8768 ± 0.0257 | 0.9993 ± 0.0011 | 0.9339 ± 0.0142 | 0.34738 ± 0.08306 |
| friday_holdout | refit | isolation_forest | 3 | 0.8053 ± 0.0192 | 0.1402 ± 0.0757 | 0.0017 ± 0.0010 | 0.0033 ± 0.0019 | 0.02418 ± 0.00104 |
| friday_holdout | train | majority_class | 3 | 0.7112 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | single_feature | 3 | 0.9197 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00428 ± 0.00000 |
| friday_holdout | train | logistic_regression | 3 | 0.7744 ± 0.0000 | 0.9713 ± 0.0000 | 0.3735 ± 0.0000 | 0.5395 ± 0.0000 | 0.02720 ± 0.00000 |
| friday_holdout | train | random_forest | 3 | 0.9980 ± 0.0006 | 0.9801 ± 0.0051 | 0.9964 ± 0.0009 | 0.9881 ± 0.0029 | 0.04993 ± 0.01303 |
| friday_holdout | train | hist_gradient_boosting | 3 | 0.9763 ± 0.0048 | 0.9722 ± 0.0014 | 0.6893 ± 0.0001 | 0.8067 ± 0.0005 | 0.04858 ± 0.00251 |
| friday_holdout | train | isolation_forest | 3 | 0.8259 ± 0.0205 | 0.3094 ± 0.2278 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.02482 ± 0.00237 |
| random | train | majority_class | 1 | 0.4597 | n/a | 0.0000 | 0.0000 | 0.00000 |
| random | train | single_feature | 1 | 0.9202 | 0.9994 | 0.5031 | 0.6693 | 0.00024 |
| random | train | logistic_regression | 1 | 0.9978 | 0.9702 | 0.9930 | 0.9815 | 0.02596 |
| random | train | random_forest | 1 | 1.0000 | 0.9740 | 1.0000 | 0.9868 | 0.02270 |
| random | train | hist_gradient_boosting | 1 | 0.9999 | 0.9761 | 1.0000 | 0.9879 | 0.02084 |
| random | train | isolation_forest | 1 | 0.6714 | 0.6730 | 0.0455 | 0.0853 | 0.01882 |
| time_blocked_gap0 | train | hist_gradient_boosting | 1 | 1.0000 | 0.9783 | 1.0000 | 0.9890 | 0.01930 |
| time_blocked_gap120 | train | majority_class | 3 | 0.4076 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| time_blocked_gap120 | train | single_feature | 3 | 0.8949 ± 0.0099 | 0.9805 ± 0.0330 | 0.5151 ± 0.0046 | 0.6752 ± 0.0040 | 0.00740 ± 0.01253 |
| time_blocked_gap120 | train | logistic_regression | 3 | 0.9723 ± 0.0000 | 0.9788 ± 0.0000 | 0.9761 ± 0.0000 | 0.9774 ± 0.0000 | 0.01452 ± 0.00000 |
| time_blocked_gap120 | train | random_forest | 3 | 0.9999 ± 0.0000 | 0.9704 ± 0.0012 | 0.9997 ± 0.0000 | 0.9848 ± 0.0006 | 0.02097 ± 0.00087 |
| time_blocked_gap120 | train | hist_gradient_boosting | 3 | 0.9999 ± 0.0000 | 0.9705 ± 0.0015 | 0.9999 ± 0.0000 | 0.9850 ± 0.0008 | 0.02089 ± 0.00109 |
| time_blocked_gap120 | train | isolation_forest | 3 | 0.6496 ± 0.0107 | 0.3641 ± 0.1514 | 0.0205 ± 0.0144 | 0.0388 ± 0.0267 | 0.02194 ± 0.00168 |
| time_blocked_gap300 | train | hist_gradient_boosting | 1 | 0.9999 | 0.9594 | 0.9999 | 0.9792 | 0.01795 |
| time_blocked_gap600 | train | hist_gradient_boosting | 1 | 0.9994 | 0.8834 | 0.9996 | 0.9379 | 0.02156 |

## Binary results, UDP flows only

| Split | Fit | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 3 | 0.0000 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | single_feature | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.01142 ± 0.00000 |
| friday_holdout | refit | logistic_regression | 3 | 0.0000 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | random_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00309 ± 0.00227 |
| friday_holdout | refit | hist_gradient_boosting | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.02493 ± 0.00251 |
| friday_holdout | refit | isolation_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00672 ± 0.00067 |
| friday_holdout | train | majority_class | 3 | 0.0000 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | single_feature | 3 | 0.0000 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | logistic_regression | 3 | 0.0000 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | random_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00033 ± 0.00017 |
| friday_holdout | train | hist_gradient_boosting | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00007 ± 0.00004 |
| friday_holdout | train | isolation_forest | 3 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00579 ± 0.00081 |
| random | train | majority_class | 1 | 0.0003 | n/a | 0.0000 | 0.0000 | 0.00000 |
| random | train | single_feature | 1 | 0.0132 | n/a | 0.0000 | 0.0000 | 0.00000 |
| random | train | logistic_regression | 1 | 0.0799 | 0.5000 | 0.0196 | 0.0377 | 0.00001 |
| random | train | random_forest | 1 | 0.9614 | 0.1111 | 1.0000 | 0.2000 | 0.00204 |
| random | train | hist_gradient_boosting | 1 | 0.8615 | 0.2988 | 0.9608 | 0.4558 | 0.00058 |
| random | train | isolation_forest | 1 | 0.0022 | 0.0000 | 0.0000 | 0.0000 | 0.00556 |
| time_blocked_gap0 | train | hist_gradient_boosting | 1 | 0.9308 | 0.3451 | 0.9800 | 0.5104 | 0.00046 |
| time_blocked_gap120 | train | majority_class | 3 | 0.0003 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| time_blocked_gap120 | train | single_feature | 3 | 0.0171 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| time_blocked_gap120 | train | logistic_regression | 3 | 0.0306 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00001 ± 0.00000 |
| time_blocked_gap120 | train | random_forest | 3 | 0.9656 ± 0.0016 | 0.4807 ± 0.0830 | 0.9839 ± 0.0000 | 0.6430 ± 0.0769 | 0.00033 ± 0.00012 |
| time_blocked_gap120 | train | hist_gradient_boosting | 3 | 0.5109 ± 0.1450 | 0.4384 ± 0.0499 | 0.9462 ± 0.0093 | 0.5979 ± 0.0438 | 0.00036 ± 0.00007 |
| time_blocked_gap120 | train | isolation_forest | 3 | 0.0035 ± 0.0002 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00440 ± 0.00026 |
| time_blocked_gap300 | train | hist_gradient_boosting | 1 | 0.9821 | 0.1272 | 1.0000 | 0.2257 | 0.00172 |
| time_blocked_gap600 | train | hist_gradient_boosting | 1 | 0.2080 | 0.2151 | 0.8000 | 0.3390 | 0.00036 |

## Binary results, unseen patterns only

| Split | Fit | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 3 | 0.5817 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | single_feature | 3 | 0.9878 ± 0.0000 | 0.9493 ± 0.0000 | 0.9910 ± 0.0000 | 0.9697 ± 0.0000 | 0.07359 ± 0.00000 |
| friday_holdout | refit | logistic_regression | 3 | 0.9971 ± 0.0000 | 0.9841 ± 0.0000 | 0.9901 ± 0.0000 | 0.9871 ± 0.0000 | 0.02231 ± 0.00000 |
| friday_holdout | refit | random_forest | 3 | 0.9993 ± 0.0009 | 0.9690 ± 0.0096 | 0.9976 ± 0.0035 | 0.9831 ± 0.0055 | 0.04444 ± 0.01418 |
| friday_holdout | refit | hist_gradient_boosting | 3 | 0.9994 ± 0.0004 | 0.8381 ± 0.0406 | 0.9983 ± 0.0029 | 0.9108 ± 0.0233 | 0.27106 ± 0.08219 |
| friday_holdout | refit | isolation_forest | 3 | 0.8099 ± 0.0278 | 0.1178 ± 0.0666 | 0.0044 ± 0.0026 | 0.0085 ± 0.0049 | 0.04479 ± 0.00439 |
| friday_holdout | train | majority_class | 3 | 0.7071 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | single_feature | 3 | 0.8875 ± 0.0000 | 0.1937 ± 0.0000 | 0.0002 ± 0.0000 | 0.0004 ± 0.0000 | 0.00212 ± 0.00000 |
| friday_holdout | train | logistic_regression | 3 | 0.8530 ± 0.0000 | 0.9842 ± 0.0000 | 0.5438 ± 0.0000 | 0.7005 ± 0.0000 | 0.02104 ± 0.00000 |
| friday_holdout | train | random_forest | 3 | 0.9971 ± 0.0008 | 0.9825 ± 0.0039 | 0.9947 ± 0.0013 | 0.9885 ± 0.0023 | 0.04284 ± 0.00968 |
| friday_holdout | train | hist_gradient_boosting | 3 | 0.9720 ± 0.0068 | 0.9803 ± 0.0028 | 0.5477 ± 0.0001 | 0.7028 ± 0.0007 | 0.02651 ± 0.00392 |
| friday_holdout | train | isolation_forest | 3 | 0.7994 ± 0.0188 | 0.2852 ± 0.2145 | 0.0085 ± 0.0074 | 0.0164 ± 0.0143 | 0.04133 ± 0.00227 |
| random | train | majority_class | 1 | 0.1367 | n/a | 0.0000 | 0.0000 | 0.00000 |
| random | train | single_feature | 1 | 0.9594 | 0.9976 | 0.9467 | 0.9715 | 0.00036 |
| random | train | logistic_regression | 1 | 0.9815 | 0.9210 | 0.9729 | 0.9462 | 0.01321 |
| random | train | random_forest | 1 | 0.9999 | 0.8601 | 0.9998 | 0.9247 | 0.02576 |
| random | train | hist_gradient_boosting | 1 | 0.9995 | 0.9219 | 1.0000 | 0.9594 | 0.01342 |
| random | train | isolation_forest | 1 | 0.4390 | 0.2963 | 0.0900 | 0.1381 | 0.03385 |
| time_blocked_gap0 | train | hist_gradient_boosting | 1 | 0.9992 | 0.8841 | 0.9994 | 0.9382 | 0.02101 |
| time_blocked_gap120 | train | majority_class | 3 | 0.1380 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| time_blocked_gap120 | train | single_feature | 3 | 0.8790 ± 0.0439 | 0.9363 ± 0.1073 | 0.8574 ± 0.0049 | 0.8933 ± 0.0534 | 0.01066 ± 0.01804 |
| time_blocked_gap120 | train | logistic_regression | 3 | 0.8358 ± 0.0000 | 0.9015 ± 0.0000 | 0.8949 ± 0.0000 | 0.8982 ± 0.0000 | 0.01566 ± 0.00000 |
| time_blocked_gap120 | train | random_forest | 3 | 0.9973 ± 0.0003 | 0.8522 ± 0.0043 | 0.9982 ± 0.0001 | 0.9195 ± 0.0025 | 0.02772 ± 0.00095 |
| time_blocked_gap120 | train | hist_gradient_boosting | 3 | 0.9959 ± 0.0010 | 0.8689 ± 0.0066 | 0.9990 ± 0.0001 | 0.9294 ± 0.0038 | 0.02414 ± 0.00140 |
| time_blocked_gap120 | train | isolation_forest | 3 | 0.4333 ± 0.0310 | 0.2660 ± 0.0525 | 0.0724 ± 0.0216 | 0.1137 ± 0.0313 | 0.03153 ± 0.00222 |
| time_blocked_gap300 | train | hist_gradient_boosting | 1 | 0.9974 | 0.8199 | 0.9994 | 0.9008 | 0.02164 |
| time_blocked_gap600 | train | hist_gradient_boosting | 1 | 0.6303 | 0.1474 | 0.9742 | 0.2560 | 0.02442 |

## Binary results, excluding reverse scan flows

| Split | Fit | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 3 | 0.4664 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | single_feature | 3 | 0.9460 ± 0.0000 | 0.9212 ± 0.0000 | 0.9966 ± 0.0000 | 0.9574 ± 0.0000 | 0.07448 ± 0.00000 |
| friday_holdout | refit | logistic_regression | 3 | 0.9981 ± 0.0000 | 0.9751 ± 0.0000 | 0.9943 ± 0.0000 | 0.9846 ± 0.0000 | 0.02220 ± 0.00000 |
| friday_holdout | refit | random_forest | 3 | 0.9998 ± 0.0003 | 0.9695 ± 0.0056 | 0.9991 ± 0.0013 | 0.9841 ± 0.0030 | 0.02748 ± 0.00523 |
| friday_holdout | refit | hist_gradient_boosting | 3 | 0.9996 ± 0.0002 | 0.8644 ± 0.0260 | 0.9993 ± 0.0011 | 0.9268 ± 0.0146 | 0.13771 ± 0.03072 |
| friday_holdout | refit | isolation_forest | 3 | 0.7653 ± 0.0201 | 0.0989 ± 0.0557 | 0.0017 ± 0.0010 | 0.0033 ± 0.0019 | 0.01300 ± 0.00075 |
| friday_holdout | train | majority_class | 3 | 0.4664 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | single_feature | 3 | 0.4801 ± 0.0000 | 0.0771 ± 0.0000 | 0.0001 ± 0.0000 | 0.0003 ± 0.0000 | 0.00152 ± 0.00000 |
| friday_holdout | train | logistic_regression | 3 | 0.7334 ± 0.0000 | 0.9713 ± 0.0000 | 0.3735 ± 0.0000 | 0.5395 ± 0.0000 | 0.00965 ± 0.00000 |
| friday_holdout | train | random_forest | 3 | 0.9973 ± 0.0006 | 0.9822 ± 0.0053 | 0.9963 ± 0.0009 | 0.9892 ± 0.0030 | 0.01582 ± 0.00472 |
| friday_holdout | train | hist_gradient_boosting | 3 | 0.9756 ± 0.0042 | 0.9716 ± 0.0010 | 0.6894 ± 0.0001 | 0.8065 ± 0.0003 | 0.01760 ± 0.00063 |
| friday_holdout | train | isolation_forest | 3 | 0.7883 ± 0.0204 | 0.2528 ± 0.1965 | 0.0058 ± 0.0051 | 0.0114 ± 0.0099 | 0.01261 ± 0.00031 |
| random | train | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 |
| random | train | single_feature | 1 | 0.9096 | 0.9994 | 0.5028 | 0.6690 | 0.00009 |
| random | train | logistic_regression | 1 | 0.9973 | 0.9703 | 0.9925 | 0.9812 | 0.00965 |
| random | train | random_forest | 1 | 1.0000 | 0.9698 | 1.0000 | 0.9847 | 0.00988 |
| random | train | hist_gradient_boosting | 1 | 0.9998 | 0.9747 | 1.0000 | 0.9872 | 0.00825 |
| random | train | isolation_forest | 1 | 0.6162 | 0.5786 | 0.0455 | 0.0844 | 0.01052 |
| time_blocked_gap0 | train | hist_gradient_boosting | 1 | 1.0000 | 0.9774 | 0.9999 | 0.9885 | 0.00733 |
| time_blocked_gap120 | train | majority_class | 3 | 0.2009 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| time_blocked_gap120 | train | single_feature | 3 | 0.8827 ± 0.0093 | 0.9805 ± 0.0330 | 0.5145 ± 0.0046 | 0.6747 ± 0.0040 | 0.00270 ± 0.00457 |
| time_blocked_gap120 | train | logistic_regression | 3 | 0.9727 ± 0.0000 | 0.9791 ± 0.0000 | 0.9753 ± 0.0000 | 0.9772 ± 0.0000 | 0.00525 ± 0.00000 |
| time_blocked_gap120 | train | random_forest | 3 | 0.9999 ± 0.0000 | 0.9694 ± 0.0012 | 0.9997 ± 0.0000 | 0.9843 ± 0.0006 | 0.00793 ± 0.00032 |
| time_blocked_gap120 | train | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9697 ± 0.0015 | 0.9998 ± 0.0000 | 0.9845 ± 0.0008 | 0.00786 ± 0.00041 |
| time_blocked_gap120 | train | isolation_forest | 3 | 0.5949 ± 0.0120 | 0.3006 ± 0.1385 | 0.0205 ± 0.0144 | 0.0383 ± 0.0264 | 0.01086 ± 0.00048 |
| time_blocked_gap300 | train | hist_gradient_boosting | 1 | 0.9999 | 0.9531 | 0.9999 | 0.9760 | 0.00763 |
| time_blocked_gap600 | train | hist_gradient_boosting | 1 | 0.9937 | 0.8807 | 0.9992 | 0.9362 | 0.00802 |

## Binary results at the strict budget (`fpr_0.001`), all flows

| Split | Fit | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 3 | 0.4659 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | single_feature | 3 | 0.9447 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | refit | logistic_regression | 3 | 0.9978 ± 0.0000 | 0.9972 ± 0.0000 | 0.9712 ± 0.0000 | 0.9840 ± 0.0000 | 0.00235 ± 0.00000 |
| friday_holdout | refit | random_forest | 3 | 0.9998 ± 0.0003 | 0.9909 ± 0.0029 | 0.9970 ± 0.0001 | 0.9940 ± 0.0014 | 0.00795 ± 0.00258 |
| friday_holdout | refit | hist_gradient_boosting | 3 | 0.9995 ± 0.0002 | 0.9743 ± 0.0075 | 0.9952 ± 0.0005 | 0.9846 ± 0.0037 | 0.02293 ± 0.00683 |
| friday_holdout | refit | isolation_forest | 3 | 0.7640 ± 0.0201 | 0.0584 ± 0.0477 | 0.0001 ± 0.0001 | 0.0001 ± 0.0001 | 0.00098 ± 0.00010 |
| friday_holdout | train | majority_class | 3 | 0.4659 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | single_feature | 3 | 0.4801 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| friday_holdout | train | logistic_regression | 3 | 0.7326 ± 0.0000 | 0.9959 ± 0.0000 | 0.3725 ± 0.0000 | 0.5423 ± 0.0000 | 0.00133 ± 0.00000 |
| friday_holdout | train | random_forest | 3 | 0.9973 ± 0.0006 | 0.9980 ± 0.0002 | 0.7849 ± 0.1858 | 0.8708 ± 0.1144 | 0.00135 ± 0.00017 |
| friday_holdout | train | hist_gradient_boosting | 3 | 0.9751 ± 0.0045 | 0.9929 ± 0.0075 | 0.4781 ± 0.1781 | 0.6325 ± 0.1511 | 0.00380 ± 0.00500 |
| friday_holdout | train | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.0576 ± 0.0214 | 0.0001 ± 0.0000 | 0.0001 ± 0.0001 | 0.00099 ± 0.00005 |
| random | train | majority_class | 1 | 0.2409 | n/a | 0.0000 | 0.0000 | 0.00000 |
| random | train | single_feature | 1 | 0.9092 | 0.9994 | 0.5028 | 0.6690 | 0.00009 |
| random | train | logistic_regression | 1 | 0.9973 | 0.9968 | 0.9438 | 0.9696 | 0.00096 |
| random | train | random_forest | 1 | 1.0000 | 0.9971 | 1.0000 | 0.9985 | 0.00092 |
| random | train | hist_gradient_boosting | 1 | 0.9998 | 0.9973 | 1.0000 | 0.9986 | 0.00087 |
| random | train | isolation_forest | 1 | 0.6160 | 0.1049 | 0.0004 | 0.0008 | 0.00115 |
| time_blocked_gap0 | train | hist_gradient_boosting | 1 | 1.0000 | 0.9960 | 0.9991 | 0.9976 | 0.00126 |
| time_blocked_gap120 | train | majority_class | 3 | 0.2009 ± 0.0000 | n/a | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 |
| time_blocked_gap120 | train | single_feature | 3 | 0.8825 ± 0.0093 | 0.9964 ± 0.0054 | 0.3497 ± 0.2809 | 0.4679 ± 0.3623 | 0.00006 ± 0.00000 |
| time_blocked_gap120 | train | logistic_regression | 3 | 0.9711 ± 0.0000 | 0.9729 ± 0.0000 | 0.0268 ± 0.0000 | 0.0521 ± 0.0000 | 0.00019 ± 0.00000 |
| time_blocked_gap120 | train | random_forest | 3 | 0.9999 ± 0.0000 | 0.9980 ± 0.0013 | 0.9945 ± 0.0016 | 0.9962 ± 0.0003 | 0.00049 ± 0.00033 |
| time_blocked_gap120 | train | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9984 ± 0.0013 | 0.9916 ± 0.0010 | 0.9950 ± 0.0002 | 0.00039 ± 0.00032 |
| time_blocked_gap120 | train | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.3678 ± 0.0975 | 0.0021 ± 0.0007 | 0.0041 ± 0.0014 | 0.00087 ± 0.00007 |
| time_blocked_gap300 | train | hist_gradient_boosting | 1 | 0.9999 | 0.9933 | 0.9960 | 0.9946 | 0.00104 |
| time_blocked_gap600 | train | hist_gradient_boosting | 1 | 0.9937 | 0.9981 | 0.9698 | 0.9838 | 0.00011 |

## Binary results at the best validation F1, all flows

| Split | Fit | Model | Seeds | PR-AUC | Precision | Recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 3 | 0.4659 ± 0.0000 | 0.4659 ± 0.0000 | 1.0000 ± 0.0000 | 0.6356 ± 0.0000 | 1.00000 ± 0.00000 |
| friday_holdout | refit | single_feature | 3 | 0.9447 ± 0.0000 | 0.8826 ± 0.0000 | 0.9966 ± 0.0000 | 0.9362 ± 0.0000 | 0.11556 ± 0.00000 |
| friday_holdout | refit | logistic_regression | 3 | 0.9978 ± 0.0000 | 0.4659 ± 0.0000 | 1.0000 ± 0.0000 | 0.6356 ± 0.0000 | 0.99986 ± 0.00000 |
| friday_holdout | refit | random_forest | 3 | 0.9998 ± 0.0003 | 0.9546 ± 0.0115 | 0.9991 ± 0.0014 | 0.9763 ± 0.0058 | 0.04152 ± 0.01114 |
| friday_holdout | refit | hist_gradient_boosting | 3 | 0.9995 ± 0.0002 | 0.6189 ± 0.0921 | 1.0000 ± 0.0000 | 0.7619 ± 0.0726 | 0.55991 ± 0.23119 |
| friday_holdout | refit | isolation_forest | 3 | 0.7640 ± 0.0201 | 0.7537 ± 0.0166 | 0.5682 ± 0.1310 | 0.6430 ± 0.0889 | 0.16073 ± 0.03078 |
| friday_holdout | train | majority_class | 3 | 0.4659 ± 0.0000 | 0.4659 ± 0.0000 | 1.0000 ± 0.0000 | 0.6356 ± 0.0000 | 1.00000 ± 0.00000 |
| friday_holdout | train | single_feature | 3 | 0.4801 ± 0.0000 | 0.4374 ± 0.0000 | 0.6222 ± 0.0000 | 0.5136 ± 0.0000 | 0.69807 ± 0.00000 |
| friday_holdout | train | logistic_regression | 3 | 0.7326 ± 0.0000 | 0.4660 ± 0.0000 | 1.0000 ± 0.0000 | 0.6358 ± 0.0000 | 0.99930 ± 0.00000 |
| friday_holdout | train | random_forest | 3 | 0.9973 ± 0.0006 | 0.9683 ± 0.0111 | 0.9964 ± 0.0010 | 0.9821 ± 0.0055 | 0.02853 ± 0.01036 |
| friday_holdout | train | hist_gradient_boosting | 3 | 0.9751 ± 0.0045 | 0.8540 ± 0.0712 | 0.9969 ± 0.0019 | 0.9188 ± 0.0419 | 0.15351 ± 0.08705 |
| friday_holdout | train | isolation_forest | 3 | 0.7867 ± 0.0205 | 0.7817 ± 0.0370 | 0.6694 ± 0.1215 | 0.7181 ± 0.0828 | 0.16165 ± 0.03143 |
| random | train | majority_class | 1 | 0.2409 | 0.2409 | 1.0000 | 0.3882 | 1.00000 |
| random | train | single_feature | 1 | 0.9092 | 0.8321 | 0.9773 | 0.8989 | 0.06256 |
| random | train | logistic_regression | 1 | 0.9973 | 0.9853 | 0.9832 | 0.9843 | 0.00465 |
| random | train | random_forest | 1 | 1.0000 | 0.9998 | 0.9997 | 0.9997 | 0.00008 |
| random | train | hist_gradient_boosting | 1 | 0.9998 | 0.9999 | 0.9998 | 0.9998 | 0.00004 |
| random | train | isolation_forest | 1 | 0.6160 | 0.4722 | 0.9974 | 0.6410 | 0.35370 |
| time_blocked_gap0 | train | hist_gradient_boosting | 1 | 1.0000 | 0.9998 | 0.9947 | 0.9973 | 0.00005 |
| time_blocked_gap120 | train | majority_class | 3 | 0.2009 ± 0.0000 | 0.2009 ± 0.0000 | 1.0000 ± 0.0000 | 0.3345 ± 0.0000 | 1.00000 ± 0.00000 |
| time_blocked_gap120 | train | single_feature | 3 | 0.8825 ± 0.0093 | 0.7976 ± 0.0112 | 0.9546 ± 0.0046 | 0.8690 ± 0.0048 | 0.06095 ± 0.00457 |
| time_blocked_gap120 | train | logistic_regression | 3 | 0.9711 ± 0.0000 | 0.9801 ± 0.0000 | 0.9715 ± 0.0000 | 0.9758 ± 0.0000 | 0.00496 ± 0.00000 |
| time_blocked_gap120 | train | random_forest | 3 | 0.9999 ± 0.0000 | 0.9999 ± 0.0001 | 0.9888 ± 0.0009 | 0.9943 ± 0.0004 | 0.00003 ± 0.00004 |
| time_blocked_gap120 | train | hist_gradient_boosting | 3 | 0.9984 ± 0.0007 | 0.9995 ± 0.0003 | 0.9879 ± 0.0020 | 0.9937 ± 0.0009 | 0.00012 ± 0.00007 |
| time_blocked_gap120 | train | isolation_forest | 3 | 0.5948 ± 0.0120 | 0.5191 ± 0.0295 | 0.7768 ± 0.0344 | 0.6221 ± 0.0287 | 0.18139 ± 0.01902 |
| time_blocked_gap300 | train | hist_gradient_boosting | 1 | 0.9999 | 0.9959 | 0.9897 | 0.9928 | 0.00063 |
| time_blocked_gap600 | train | hist_gradient_boosting | 1 | 0.9937 | 0.9981 | 0.9698 | 0.9838 | 0.00011 |

## Precision at realistic attack rates

TCP flows only, seed mean.

| Split | Fit | Model | Precision at 1.0% attacks | Precision at 0.1% attacks |
|---|---|---|---|---|
| friday_holdout | refit | majority_class | n/a | n/a |
| friday_holdout | refit | single_feature | 0.0494 ± 0.0000 | 0.0051 ± 0.0000 |
| friday_holdout | refit | logistic_regression | 0.1289 ± 0.0000 | 0.0145 ± 0.0000 |
| friday_holdout | refit | random_forest | 0.1212 ± 0.0207 | 0.0135 ± 0.0026 |
| friday_holdout | refit | hist_gradient_boosting | 0.0292 ± 0.0065 | 0.0030 ± 0.0007 |
| friday_holdout | refit | isolation_forest | 0.0007 ± 0.0004 | 0.0001 ± 0.0000 |
| friday_holdout | train | majority_class | n/a | n/a |
| friday_holdout | train | single_feature | 0.0003 ± 0.0000 | 0.0000 ± 0.0000 |
| friday_holdout | train | logistic_regression | 0.1218 ± 0.0000 | 0.0136 ± 0.0000 |
| friday_holdout | train | random_forest | 0.1739 ± 0.0423 | 0.0206 ± 0.0060 |
| friday_holdout | train | hist_gradient_boosting | 0.1255 ± 0.0055 | 0.0140 ± 0.0007 |
| friday_holdout | train | isolation_forest | 0.0023 ± 0.0019 | 0.0002 ± 0.0002 |
| random | train | majority_class | n/a | n/a |
| random | train | single_feature | 0.9556 | 0.6810 |
| random | train | logistic_regression | 0.2787 | 0.0369 |
| random | train | random_forest | 0.3080 | 0.0422 |
| random | train | hist_gradient_boosting | 0.3265 | 0.0458 |
| random | train | isolation_forest | 0.0238 | 0.0024 |
| time_blocked_gap0 | train | hist_gradient_boosting | 0.3436 | 0.0493 |
| time_blocked_gap120 | train | majority_class | n/a | n/a |
| time_blocked_gap120 | train | single_feature | 0.7106 ± 0.4475 | 0.5115 ± 0.4228 |
| time_blocked_gap120 | train | logistic_regression | 0.4044 ± 0.0000 | 0.0630 ± 0.0000 |
| time_blocked_gap120 | train | random_forest | 0.3252 ± 0.0090 | 0.0456 ± 0.0018 |
| time_blocked_gap120 | train | hist_gradient_boosting | 0.3262 ± 0.0114 | 0.0458 ± 0.0023 |
| time_blocked_gap120 | train | isolation_forest | 0.0093 ± 0.0065 | 0.0009 ± 0.0007 |
| time_blocked_gap300 | train | hist_gradient_boosting | 0.3601 | 0.0528 |
| time_blocked_gap600 | train | hist_gradient_boosting | 0.3190 | 0.0444 |

## Binary confusion counts, seed 42

| Split | Fit | Model | TP | FN | FP | TN |
|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 0 | 254,944 | 0 | 292,318 |
| friday_holdout | refit | single_feature | 254,069 | 875 | 22,368 | 269,950 |
| friday_holdout | refit | logistic_regression | 253,492 | 1,452 | 7,034 | 285,284 |
| friday_holdout | refit | random_forest | 254,887 | 57 | 6,504 | 285,814 |
| friday_holdout | refit | hist_gradient_boosting | 254,940 | 4 | 50,328 | 241,990 |
| friday_holdout | refit | isolation_forest | 572 | 254,372 | 3,992 | 288,326 |
| friday_holdout | train | majority_class | 0 | 254,944 | 0 | 292,318 |
| friday_holdout | train | single_feature | 37 | 254,907 | 443 | 291,875 |
| friday_holdout | train | logistic_regression | 95,212 | 159,732 | 2,816 | 289,502 |
| friday_holdout | train | random_forest | 254,151 | 793 | 3,689 | 288,629 |
| friday_holdout | train | hist_gradient_boosting | 175,722 | 79,222 | 5,021 | 287,297 |
| friday_holdout | train | isolation_forest | 2,724 | 252,220 | 3,719 | 288,599 |
| random | train | majority_class | 0 | 101,086 | 0 | 318,608 |
| random | train | single_feature | 50,823 | 50,263 | 28 | 318,580 |
| random | train | logistic_regression | 100,325 | 761 | 3,100 | 315,508 |
| random | train | random_forest | 101,084 | 2 | 3,156 | 315,452 |
| random | train | hist_gradient_boosting | 101,084 | 2 | 2,633 | 315,975 |
| random | train | isolation_forest | 4,599 | 96,487 | 3,350 | 315,258 |
| time_blocked_gap0 | train | hist_gradient_boosting | 101,089 | 11 | 2,374 | 316,242 |
| time_blocked_gap120 | train | majority_class | 0 | 83,048 | 0 | 330,384 |
| time_blocked_gap120 | train | single_feature | 42,511 | 40,537 | 20 | 330,364 |
| time_blocked_gap120 | train | logistic_regression | 80,994 | 2,054 | 1,777 | 328,607 |
| time_blocked_gap120 | train | random_forest | 83,020 | 28 | 2,665 | 327,719 |
| time_blocked_gap120 | train | hist_gradient_boosting | 83,030 | 18 | 2,793 | 327,591 |
| time_blocked_gap120 | train | isolation_forest | 3,084 | 79,964 | 3,616 | 326,768 |
| time_blocked_gap300 | train | hist_gradient_boosting | 49,720 | 5 | 2,490 | 318,140 |
| time_blocked_gap600 | train | hist_gradient_boosting | 18,579 | 14 | 2,558 | 311,341 |

## False-positive behaviour, seed 42

| Split | Fit | Model | True benign flagged | Attempted flagged | Reverse flows flagged | By protocol | Top ports |
|---|---|---|---|---|---|---|---|
| friday_holdout | refit | majority_class | 0 | 0 of 4,067 | 0 of 644 | {} | {} |
| friday_holdout | refit | single_feature | 18,301 | 4,067 of 4,067 | 644 of 644 | {'6': 20063, '17': 2154, '1': 151} | {'80': 9388, '443': 4578, '8080': 4067, '137': 1307, '138': 307, '0': 151, '5353': 130, '139': 121, '3268': 86, '389': 83} |
| friday_holdout | refit | logistic_regression | 3,210 | 3,824 of 4,067 | 560 of 644 | {'6': 7026, '1': 8} | {'8080': 3824, '443': 1772, '80': 304, '3268': 192, '389': 156, '465': 138, '42668': 10, '58056': 9, '51903': 8, '63910': 8} |
| friday_holdout | refit | random_forest | 2,607 | 3,897 of 4,067 | 83 of 644 | {'6': 6199, '17': 207, '1': 98} | {'8080': 3897, '443': 781, '80': 726, '53': 148, '0': 98, '389': 41, '137': 35, '465': 33, '3268': 29, '445': 14} |
| friday_holdout | refit | hist_gradient_boosting | 46,422 | 3,906 of 4,067 | 644 of 644 | {'6': 45219, '17': 4958, '1': 151} | {'443': 24819, '80': 10684, '8080': 3907, '53': 2343, '137': 1339, '389': 1026, '22': 981, '3268': 493, '21': 477, '88': 436} |
| friday_holdout | refit | isolation_forest | 3,992 | 0 of 4,067 | 1 of 644 | {'6': 2624, '17': 1348, '1': 20} | {'443': 1441, '53': 1249, '80': 442, '389': 97, '3268': 90, '138': 45, '137': 28, '0': 20, '445': 16, '5353': 15} |
| friday_holdout | train | majority_class | 0 | 0 of 4,067 | 0 of 644 | {} | {} |
| friday_holdout | train | single_feature | 443 | 0 of 4,067 | 0 of 644 | {'6': 443} | {'80': 326, '443': 117} |
| friday_holdout | train | logistic_regression | 2,816 | 0 of 4,067 | 0 of 644 | {'6': 2816} | {'443': 1980, '80': 273, '3268': 205, '389': 170, '465': 130, '8053': 5, '8051': 5, '139': 1, '52802': 1, '53145': 1} |
| friday_holdout | train | random_forest | 2,467 | 1,222 of 4,067 | 631 of 644 | {'6': 3650, '17': 35, '1': 4} | {'8080': 1222, '80': 648, '443': 519, '389': 26, '51903': 21, '3268': 18, '137': 13, '8053': 12, '8051': 12, '36114': 11} |
| friday_holdout | train | hist_gradient_boosting | 2,446 | 2,575 of 4,067 | 15 of 644 | {'6': 4865, '1': 151, '17': 5} | {'8080': 2575, '443': 1287, '80': 769, '0': 151, '389': 73, '3268': 63, '22': 22, '8053': 12, '8051': 5, '137': 5} |
| friday_holdout | train | isolation_forest | 3,719 | 0 of 4,067 | 1 of 644 | {'6': 2709, '17': 1000, '1': 10} | {'443': 1558, '53': 889, '80': 442, '389': 120, '3268': 118, '138': 52, '137': 28, '445': 17, '5353': 15, '123': 13} |
| random | train | majority_class | 0 | 0 of 2,434 | 0 of 126 | {} | {} |
| random | train | single_feature | 28 | 0 of 2,434 | 0 of 126 | {'6': 28} | {'443': 24, '80': 4} |
| random | train | logistic_regression | 2,583 | 517 of 2,434 | 26 of 126 | {'6': 3082, '1': 17, '17': 1} | {'443': 1479, '8080': 503, '80': 379, '465': 142, '3268': 79, '389': 56, '445': 48, '54031': 21, '51296': 20, '64399': 20} |
| random | train | random_forest | 3,016 | 140 of 2,434 | 10 of 126 | {'6': 2695, '17': 408, '1': 53} | {'443': 1444, '80': 850, '137': 180, '53': 114, '8080': 102, '0': 53, '389': 51, '21': 29, '3268': 27, '138': 24} |
| random | train | hist_gradient_boosting | 2,335 | 298 of 2,434 | 6 of 126 | {'6': 2474, '17': 115, '1': 44} | {'443': 1266, '80': 677, '389': 103, '3268': 90, '21': 73, '8080': 72, '53': 53, '0': 44, '445': 31, '137': 20} |
| random | train | isolation_forest | 3,350 | 0 of 2,434 | 1 of 126 | {'6': 2235, '17': 1110, '1': 5} | {'443': 1563, '53': 1039, '80': 343, '389': 109, '3268': 101, '138': 27, '137': 17, '445': 15, '5353': 14, '123': 5} |
| time_blocked_gap0 | train | hist_gradient_boosting | 2,060 | 314 of 2,401 | 40 of 40 | {'6': 2245, '17': 93, '1': 36} | {'80': 591, '443': 471, '54031': 97, '61350': 73, '43216': 68, '65226': 64, '53': 62, '38739': 57, '59793': 40, '0': 36} |
| time_blocked_gap120 | train | majority_class | 0 | 0 of 2,598 | 0 of 45 | {} | {} |
| time_blocked_gap120 | train | single_feature | 20 | 0 of 2,598 | 0 of 45 | {'6': 20} | {'443': 17, '80': 3} |
| time_blocked_gap120 | train | logistic_regression | 1,776 | 1 of 2,598 | 44 of 45 | {'6': 1751, '1': 23, '17': 3} | {'443': 684, '80': 154, '54031': 97, '3268': 80, '61350': 73, '35515': 68, '43216': 68, '65226': 64, '389': 57, '38739': 57} |
| time_blocked_gap120 | train | random_forest | 2,296 | 369 of 2,598 | 45 of 45 | {'6': 2480, '17': 96, '1': 89} | {'80': 669, '443': 481, '54031': 97, '0': 89, '61350': 73, '35515': 68, '43216': 68, '65226': 64, '445': 58, '38739': 57} |
| time_blocked_gap120 | train | hist_gradient_boosting | 2,383 | 410 of 2,598 | 45 of 45 | {'6': 2659, '17': 87, '1': 47} | {'80': 711, '443': 538, '54031': 97, '61350': 73, '35515': 68, '43216': 68, '65226': 64, '389': 61, '38739': 57, '0': 47} |
| time_blocked_gap120 | train | isolation_forest | 3,614 | 2 of 2,598 | 1 of 45 | {'6': 2639, '17': 957, '1': 20} | {'443': 1684, '53': 884, '80': 275, '389': 93, '3268': 88, '138': 58, '0': 20, '445': 18, '137': 8, '5353': 7} |
| time_blocked_gap300 | train | hist_gradient_boosting | 2,105 | 385 of 2,432 | 45 of 45 | {'6': 2102, '17': 350, '1': 38} | {'80': 627, '443': 429, '53': 335, '54031': 97, '61350': 73, '43216': 68, '65226': 64, '38739': 57, '59793': 40, '0': 38} |
| time_blocked_gap600 | train | hist_gradient_boosting | 2,286 | 272 of 1,143 | 41 of 41 | {'6': 2448, '17': 73, '1': 37} | {'443': 661, '80': 538, '54031': 97, '61350': 73, '43216': 68, '21': 65, '65226': 64, '38739': 57, '8080': 46, '53': 43} |

## Flagged share by label: friday_holdout, fit on refit

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 292,318 |  | 0.000 ± 0.000 | 0.077 ± 0.000 | 0.024 ± 0.000 | 0.029 ± 0.006 | 0.140 ± 0.031 | 0.013 ± 0.001 |
| Botnet | 736 |  | 0.000 ± 0.000 | 0.060 ± 0.000 | 0.000 ± 0.000 | 0.680 ± 0.462 | 0.774 ± 0.376 | 0.060 ± 0.000 |
| DDoS | 95,144 |  | 0.000 ± 0.000 | 0.999 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.004 ± 0.003 |
| Portscan | 159,064 |  | 0.000 ± 0.000 | 1.000 ± 0.000 | 0.996 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |

## Flagged share by label, unseen patterns: friday_holdout, fit on refit

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 69,489 |  | 0.000 ± 0.000 | 0.074 ± 0.000 | 0.022 ± 0.000 | 0.044 ± 0.014 | 0.271 ± 0.082 | 0.045 ± 0.004 |
| Botnet | 736 |  | 0.000 ± 0.000 | 0.060 ± 0.000 | 0.000 ± 0.000 | 0.680 ± 0.462 | 0.774 ± 0.376 | 0.060 ± 0.000 |
| DDoS | 95,144 |  | 0.000 ± 0.000 | 0.999 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.004 ± 0.003 |
| Portscan | 772 |  | 0.000 ± 0.000 | 0.922 ± 0.000 | 0.768 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |

## Flagged share by label: friday_holdout, fit on train

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 292,318 |  | 0.000 ± 0.000 | 0.002 ± 0.000 | 0.010 ± 0.000 | 0.018 ± 0.005 | 0.018 ± 0.001 | 0.013 ± 0.000 |
| Botnet | 736 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.030 ± 0.000 | 0.056 ± 0.005 | 0.006 ± 0.011 | 0.060 ± 0.000 |
| DDoS | 95,144 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.015 ± 0.014 |
| Portscan | 159,064 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.001 ± 0.000 | 0.998 ± 0.001 | 0.507 ± 0.000 | 0.000 ± 0.000 |

## Flagged share by label, unseen patterns: friday_holdout, fit on train

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 72,530 |  | 0.000 ± 0.000 | 0.002 ± 0.000 | 0.021 ± 0.000 | 0.043 ± 0.010 | 0.027 ± 0.004 | 0.041 ± 0.002 |
| Botnet | 736 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.030 ± 0.000 | 0.056 ± 0.005 | 0.006 ± 0.011 | 0.060 ± 0.000 |
| DDoS | 95,144 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.015 ± 0.014 |
| Portscan | 79,204 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.001 ± 0.000 | 0.997 ± 0.003 | 0.010 ± 0.000 | 0.000 ± 0.000 |

## Flagged share by label: time_blocked_gap120, fit on train

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 330,384 |  | 0.000 ± 0.000 | 0.003 ± 0.005 | 0.005 ± 0.000 | 0.008 ± 0.000 | 0.008 ± 0.000 | 0.011 ± 0.000 |
| Botnet | 162 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.086 ± 0.000 |
| DDoS | 16,145 |  | 0.000 ± 0.000 | 0.965 ± 0.028 | 0.999 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.030 ± 0.052 |
| DoS GoldenEye | 3,071 |  | 0.000 ± 0.000 | 0.701 ± 0.007 | 0.674 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.180 ± 0.038 |
| DoS Hulk | 25,043 |  | 0.000 ± 0.000 | 0.997 ± 0.003 | 0.994 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.006 ± 0.008 |
| DoS Slowhttptest | 269 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.401 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.731 ± 0.004 |
| DoS Slowloris | 640 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.922 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.448 ± 0.145 |
| FTP-Patator | 788 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.985 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| Heartbleed | 3 | LOW | 0.000 ± 0.000 | 0.333 ± 0.577 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 |
| Infiltration | 8 | LOW | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.500 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.375 ± 0.000 |
| Infiltration - Portscan | 16,244 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.985 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| Portscan | 20,069 |  | 0.000 ± 0.000 | 0.002 ± 0.001 | 0.996 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| SSH-Patator | 590 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.739 ± 0.000 | 0.960 ± 0.002 | 0.992 ± 0.004 | 0.002 ± 0.001 |
| Web Attack - Brute Force | 13 | LOW | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.333 ± 0.577 |
| Web Attack - XSS | 3 | LOW | 0.000 ± 0.000 | 0.333 ± 0.577 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.556 ± 0.509 |

## Flagged share by label, unseen patterns: time_blocked_gap120, fit on train

| Label | Flows | Confidence | majority_class | single_feature | logistic_regression | random_forest | hist_gradient_boosting | isolation_forest |
|---|---|---|---|---|---|---|---|---|
| BENIGN | 83,732 |  | 0.000 ± 0.000 | 0.011 ± 0.018 | 0.016 ± 0.000 | 0.028 ± 0.001 | 0.024 ± 0.001 | 0.032 ± 0.002 |
| Botnet | 14 | LOW | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 |
| DDoS | 138 |  | 0.000 ± 0.000 | 0.742 ± 0.092 | 0.848 ± 0.000 | 1.000 ± 0.000 | 0.995 ± 0.008 | 0.097 ± 0.161 |
| DoS GoldenEye | 2,780 |  | 0.000 ± 0.000 | 0.724 ± 0.008 | 0.669 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.001 | 0.198 ± 0.042 |
| DoS Hulk | 9,457 |  | 0.000 ± 0.000 | 0.991 ± 0.006 | 0.986 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.012 ± 0.017 |
| DoS Slowhttptest | 237 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.350 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.755 ± 0.000 |
| DoS Slowloris | 359 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.897 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.235 ± 0.082 |
| FTP-Patator | 167 |  | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.958 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| Heartbleed | 3 | LOW | 0.000 ± 0.000 | 0.333 ± 0.577 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 |
| Infiltration | 8 | LOW | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.500 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.375 ± 0.000 |
| Infiltration - Portscan | 10 | LOW | 0.000 ± 0.000 | 0.033 ± 0.058 | 0.200 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.000 ± 0.000 |
| Portscan | 167 |  | 0.000 ± 0.000 | 0.044 ± 0.003 | 0.719 ± 0.000 | 1.000 ± 0.000 | 0.958 ± 0.000 | 0.002 ± 0.003 |
| SSH-Patator | 54 | LOW | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.222 ± 0.000 | 0.562 ± 0.021 | 0.907 ± 0.049 | 0.025 ± 0.011 |
| Web Attack - Brute Force | 13 | LOW | 0.000 ± 0.000 | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.333 ± 0.577 |
| Web Attack - XSS | 3 | LOW | 0.000 ± 0.000 | 0.333 ± 0.577 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.556 ± 0.509 |

## Multiclass comparison

| Split | Model | Seeds | Macro F1 | Macro F1, attacks only | Balanced accuracy |
|---|---|---|---|---|---|
| time_blocked_gap120 | majority_class | 3 | 0.0808 ± 0.0000 | 0.0000 ± 0.0000 | 0.0909 ± 0.0000 |
| time_blocked_gap120 | single_feature | 3 | 0.4272 ± 0.0335 | 0.3898 ± 0.0305 | 0.7398 ± 0.0191 |
| time_blocked_gap120 | logistic_regression | 3 | 0.8305 ± 0.0000 | 0.8139 ± 0.0000 | 0.8687 ± 0.0000 |
| time_blocked_gap120 | random_forest | 3 | 0.8928 ± 0.0080 | 0.8823 ± 0.0088 | 0.8684 ± 0.0025 |
| time_blocked_gap120 | hist_gradient_boosting | 3 | 0.8887 ± 0.0032 | 0.8777 ± 0.0035 | 0.8707 ± 0.0038 |

## Multiclass per-class results

| Class | Flows | Confidence | majority_class (P / R) | single_feature (P / R) | logistic_regression (P / R) | random_forest (P / R) | hist_gradient_boosting (P / R) |
|---|---|---|---|---|---|---|---|
| BENIGN | 330,384 |  | 0.799 ± 0.000 / 1.000 ± 0.000 | 0.999 ± 0.000 / 0.672 ± 0.091 | 0.999 ± 0.000 / 0.994 ± 0.000 | 0.998 ± 0.000 / 0.998 ± 0.000 | 0.998 ± 0.000 / 1.000 ± 0.000 |
| Botnet | 162 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.021 ± 0.010 / 0.889 ± 0.053 | 0.478 ± 0.000 / 1.000 ± 0.000 | 1.000 ± 0.000 / 0.988 ± 0.000 | 1.000 ± 0.000 / 0.996 ± 0.007 |
| DDoS | 16,145 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.570 ± 0.059 / 0.854 ± 0.120 | 0.979 ± 0.000 / 0.999 ± 0.000 | 1.000 ± 0.000 / 0.999 ± 0.000 | 1.000 ± 0.000 / 0.999 ± 0.000 |
| DoS GoldenEye | 3,071 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.082 ± 0.025 / 0.694 ± 0.035 | 0.963 ± 0.000 / 0.979 ± 0.000 | 1.000 ± 0.000 / 0.901 ± 0.024 | 1.000 ± 0.000 / 0.954 ± 0.009 |
| DoS Hulk | 25,043 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.477 ± 0.018 / 0.759 ± 0.057 | 0.998 ± 0.000 / 0.998 ± 0.000 | 0.999 ± 0.000 / 1.000 ± 0.000 | 0.997 ± 0.004 / 1.000 ± 0.000 |
| DoS Slowhttptest | 269 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.005 ± 0.007 / 0.088 ± 0.088 | 0.207 ± 0.000 / 0.435 ± 0.000 | 0.491 ± 0.318 / 0.311 ± 0.009 | 0.293 ± 0.009 / 0.337 ± 0.015 |
| DoS Slowloris | 640 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.011 ± 0.000 / 0.487 ± 0.249 | 0.884 ± 0.000 / 0.439 ± 0.000 | 0.968 ± 0.017 / 0.557 ± 0.002 | 0.997 ± 0.000 / 0.485 ± 0.035 |
| FTP-Patator | 788 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.497 ± 0.351 / 0.986 ± 0.001 | 0.968 ± 0.000 / 0.992 ± 0.000 | 1.000 ± 0.000 / 0.991 ± 0.004 | 1.000 ± 0.000 / 0.997 ± 0.001 |
| Infiltration - Portscan | 16,244 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.799 ± 0.255 / 0.768 ± 0.014 | 0.878 ± 0.000 / 0.807 ± 0.000 | 0.899 ± 0.000 / 0.920 ± 0.000 | 0.934 ± 0.000 / 0.922 ± 0.000 |
| Portscan | 20,069 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.811 ± 0.026 / 0.989 ± 0.002 | 0.846 ± 0.000 / 0.951 ± 0.000 | 0.936 ± 0.001 / 0.944 ± 0.000 | 0.937 ± 0.000 / 0.944 ± 0.000 |
| SSH-Patator | 590 |  | 0.000 ± 0.000 / 0.000 ± 0.000 | 0.081 ± 0.061 / 0.951 ± 0.006 | 0.942 ± 0.000 / 0.961 ± 0.000 | 1.000 ± 0.000 / 0.944 ± 0.000 | 1.000 ± 0.000 / 0.944 ± 0.000 |

## Multiclass confusion matrices

**majority_class, seed 42**

| True \ Predicted | BENIGN | Botnet | DDoS | DoS GoldenEye | DoS Hulk | DoS Slowhttptest | DoS Slowloris | FTP-Patator | Infiltration - Portscan | Portscan | SSH-Patator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 330,384 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Botnet | 162 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DDoS | 16,145 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DoS GoldenEye | 3,071 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DoS Hulk | 25,043 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DoS Slowhttptest | 269 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DoS Slowloris | 640 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| FTP-Patator | 788 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Infiltration - Portscan | 16,244 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Portscan | 20,069 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| SSH-Patator | 590 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

**single_feature, seed 42**

| True \ Predicted | BENIGN | Botnet | DDoS | DoS GoldenEye | DoS Hulk | DoS Slowhttptest | DoS Slowloris | FTP-Patator | Infiltration - Portscan | Portscan | SSH-Patator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 204,759 | 9,773 | 12,749 | 22,648 | 17,689 | 11,669 | 36,421 | 1,687 | 681 | 714 | 11,594 |
| Botnet | 0 | 149 | 0 | 1 | 0 | 1 | 10 | 0 | 0 | 0 | 1 |
| DDoS | 0 | 103 | 14,913 | 558 | 540 | 28 | 3 | 0 | 0 | 0 | 0 |
| DoS GoldenEye | 0 | 1 | 0 | 2,193 | 732 | 1 | 114 | 29 | 0 | 0 | 1 |
| DoS Hulk | 63 | 0 | 3 | 6,646 | 18,183 | 0 | 7 | 141 | 0 | 0 | 0 |
| DoS Slowhttptest | 1 | 0 | 146 | 17 | 7 | 10 | 73 | 4 | 0 | 0 | 11 |
| DoS Slowloris | 3 | 0 | 0 | 24 | 1 | 208 | 404 | 0 | 0 | 0 | 0 |
| FTP-Patator | 0 | 0 | 0 | 11 | 1 | 0 | 0 | 776 | 0 | 0 | 0 |
| Infiltration - Portscan | 55 | 2 | 7 | 62 | 157 | 83 | 72 | 0 | 12,354 | 3,452 | 0 |
| Portscan | 1 | 0 | 0 | 59 | 32 | 5 | 135 | 0 | 24 | 19,813 | 0 |
| SSH-Patator | 0 | 2 | 1 | 7 | 0 | 0 | 17 | 0 | 0 | 0 | 563 |

**logistic_regression, seed 42**

| True \ Predicted | BENIGN | Botnet | DDoS | DoS GoldenEye | DoS Hulk | DoS Slowhttptest | DoS Slowloris | FTP-Patator | Infiltration - Portscan | Portscan | SSH-Patator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 328,285 | 141 | 333 | 114 | 29 | 81 | 13 | 25 | 938 | 396 | 29 |
| Botnet | 0 | 162 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DDoS | 0 | 0 | 16,124 | 0 | 0 | 0 | 21 | 0 | 0 | 0 | 0 |
| DoS GoldenEye | 38 | 0 | 0 | 3,008 | 17 | 6 | 2 | 0 | 0 | 0 | 0 |
| DoS Hulk | 2 | 0 | 0 | 1 | 25,001 | 39 | 0 | 0 | 0 | 0 | 0 |
| DoS Slowhttptest | 151 | 0 | 0 | 0 | 0 | 117 | 1 | 0 | 0 | 0 | 0 |
| DoS Slowloris | 36 | 0 | 0 | 0 | 0 | 323 | 281 | 0 | 0 | 0 | 0 |
| FTP-Patator | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 782 | 0 | 0 | 6 |
| Infiltration - Portscan | 55 | 1 | 1 | 0 | 0 | 0 | 0 | 1 | 13,102 | 3,084 | 0 |
| Portscan | 53 | 35 | 14 | 0 | 0 | 0 | 0 | 0 | 879 | 19,088 | 0 |
| SSH-Patator | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 567 |

**random_forest, seed 42**

| True \ Predicted | BENIGN | Botnet | DDoS | DoS GoldenEye | DoS Hulk | DoS Slowhttptest | DoS Slowloris | FTP-Patator | Infiltration - Portscan | Portscan | SSH-Patator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 329,736 | 0 | 0 | 0 | 0 | 1 | 2 | 0 | 639 | 6 | 0 |
| Botnet | 2 | 160 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DDoS | 21 | 0 | 16,124 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DoS GoldenEye | 355 | 0 | 0 | 2,690 | 20 | 6 | 0 | 0 | 0 | 0 | 0 |
| DoS Hulk | 3 | 0 | 0 | 0 | 25,033 | 7 | 0 | 0 | 0 | 0 | 0 |
| DoS Slowhttptest | 176 | 0 | 0 | 0 | 0 | 81 | 12 | 0 | 0 | 0 | 0 |
| DoS Slowloris | 110 | 0 | 0 | 0 | 0 | 173 | 357 | 0 | 0 | 0 | 0 |
| FTP-Patator | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 784 | 0 | 0 | 0 |
| Infiltration - Portscan | 26 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 14,948 | 1,269 | 0 |
| Portscan | 69 | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 1,031 | 18,957 | 0 |
| SSH-Patator | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 557 |

**hist_gradient_boosting, seed 42**

| True \ Predicted | BENIGN | Botnet | DDoS | DoS GoldenEye | DoS Hulk | DoS Slowhttptest | DoS Slowloris | FTP-Patator | Infiltration - Portscan | Portscan | SSH-Patator |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BENIGN | 330,361 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 18 | 3 | 0 |
| Botnet | 0 | 162 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DDoS | 21 | 0 | 16,124 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| DoS GoldenEye | 152 | 0 | 0 | 2,900 | 11 | 8 | 0 | 0 | 0 | 0 | 0 |
| DoS Hulk | 5 | 0 | 0 | 0 | 25,036 | 2 | 0 | 0 | 0 | 0 | 0 |
| DoS Slowhttptest | 183 | 0 | 0 | 0 | 0 | 86 | 0 | 0 | 0 | 0 | 0 |
| DoS Slowloris | 137 | 0 | 0 | 0 | 0 | 208 | 295 | 0 | 0 | 0 | 0 |
| FTP-Patator | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 787 | 0 | 0 | 0 |
| Infiltration - Portscan | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 14,974 | 1,269 | 0 |
| Portscan | 83 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1,036 | 18,950 | 0 |
| SSH-Patator | 33 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 557 |

## Portscan analysis

Budget: `fpr_0.01`. Seed: 42.

**Friday Portscan by model**

| Model and fit | Portscan recall | FPR, all benign | FPR, lookalike benign | FPR, other benign | Reverse flows flagged |
|---|---|---|---|---|---|
| majority_class__train | 0.0000 | 0.00000 | 0.00000 | 0.00000 | 0.000 |
| majority_class__refit | 0.0000 | 0.00000 | 0.00000 | 0.00000 | 0.000 |
| single_feature__train | 0.0002 | 0.01270 | 0.00000 | 0.01284 | 0.000 |
| single_feature__refit | 0.9996 | 0.07652 | 0.07088 | 0.07658 | 1.000 |
| logistic_regression__train | 0.0005 | 0.00963 | 0.00000 | 0.00974 | 0.000 |
| logistic_regression__refit | 0.9958 | 0.02406 | 0.00000 | 0.02432 | 0.870 |
| random_forest__train | 0.9994 | 0.01262 | 0.00032 | 0.01275 | 0.980 |
| random_forest__refit | 1.0000 | 0.02225 | 0.00160 | 0.02247 | 0.129 |
| hist_gradient_boosting__train | 0.5067 | 0.01741 | 0.00096 | 0.01759 | 0.023 |
| hist_gradient_boosting__refit | 1.0000 | 0.17217 | 0.04821 | 0.17351 | 1.000 |
| isolation_forest__train | 0.0000 | 0.01272 | 0.00000 | 0.01286 | 0.002 |
| isolation_forest__refit | 0.0000 | 0.01366 | 0.00000 | 0.01380 | 0.002 |

**Friday Portscan against benign flows: precision, recall, F1 and confusion counts**

Other attacks are left out, so these rows compare Portscan with benign flows only.

| Model and fit | Precision | Recall | F1 | TP | FN | FP | TN |
|---|---|---|---|---|---|---|---|
| majority_class__train | n/a | 0.0000 | 0.0000 | 0 | 159,064 | 0 | 292,318 |
| majority_class__refit | n/a | 0.0000 | 0.0000 | 0 | 159,064 | 0 | 292,318 |
| single_feature__train | 0.0099 | 0.0002 | 0.0005 | 37 | 159,027 | 3,712 | 288,606 |
| single_feature__refit | 0.8767 | 0.9996 | 0.9341 | 159,003 | 61 | 22,368 | 269,950 |
| logistic_regression__train | 0.0290 | 0.0005 | 0.0010 | 84 | 158,980 | 2,816 | 289,502 |
| logistic_regression__refit | 0.9575 | 0.9958 | 0.9762 | 158,388 | 676 | 7,034 | 285,284 |
| random_forest__train | 0.9773 | 0.9994 | 0.9882 | 158,970 | 94 | 3,689 | 288,629 |
| random_forest__refit | 0.9607 | 1.0000 | 0.9799 | 159,058 | 6 | 6,504 | 285,814 |
| hist_gradient_boosting__train | 0.9406 | 0.5067 | 0.6586 | 80,599 | 78,465 | 5,090 | 287,228 |
| hist_gradient_boosting__refit | 0.7596 | 1.0000 | 0.8634 | 159,063 | 1 | 50,328 | 241,990 |
| isolation_forest__train | 0.0003 | 0.0000 | 0.0000 | 1 | 159,063 | 3,719 | 288,599 |
| isolation_forest__refit | 0.0000 | 0.0000 | 0.0000 | 0 | 159,064 | 3,992 | 288,326 |

**Friday detection by published scan window**

| Model | Window | Flows | Flagged share |
|---|---|---|---|
| random_forest__train | firewall on | 344 | 0.9709 |
| random_forest__train | sN | 2 | 0.0000 |
| random_forest__train | sO | 23 | 0.4783 |
| random_forest__train | sR | 9,015 | 0.9986 |
| random_forest__train | sS | 58,444 | 0.9997 |
| random_forest__train | sT | 80,207 | 0.9999 |
| random_forest__train | sU | 1 | 0.0000 |
| random_forest__train | sV | 11,027 | 0.9976 |
| random_forest__train | sW | 1 | 0.0000 |
| random_forest__refit | firewall on | 344 | 0.9971 |
| random_forest__refit | sN | 2 | 0.5000 |
| random_forest__refit | sO | 23 | 1.0000 |
| random_forest__refit | sR | 9,015 | 1.0000 |
| random_forest__refit | sS | 58,444 | 1.0000 |
| random_forest__refit | sT | 80,207 | 1.0000 |
| random_forest__refit | sU | 1 | 0.0000 |
| random_forest__refit | sV | 11,027 | 0.9997 |
| random_forest__refit | sW | 1 | 1.0000 |
| hist_gradient_boosting__train | firewall on | 344 | 0.4738 |
| hist_gradient_boosting__train | sN | 2 | 0.0000 |
| hist_gradient_boosting__train | sO | 23 | 1.0000 |
| hist_gradient_boosting__train | sR | 9,015 | 0.0102 |
| hist_gradient_boosting__train | sS | 58,444 | 0.0000 |
| hist_gradient_boosting__train | sT | 80,207 | 1.0000 |
| hist_gradient_boosting__train | sU | 1 | 0.0000 |
| hist_gradient_boosting__train | sV | 11,027 | 0.0102 |
| hist_gradient_boosting__train | sW | 1 | 1.0000 |
| hist_gradient_boosting__refit | firewall on | 344 | 1.0000 |
| hist_gradient_boosting__refit | sN | 2 | 1.0000 |
| hist_gradient_boosting__refit | sO | 23 | 1.0000 |
| hist_gradient_boosting__refit | sR | 9,015 | 1.0000 |
| hist_gradient_boosting__refit | sS | 58,444 | 1.0000 |
| hist_gradient_boosting__refit | sT | 80,207 | 1.0000 |
| hist_gradient_boosting__refit | sU | 1 | 0.0000 |
| hist_gradient_boosting__refit | sV | 11,027 | 1.0000 |
| hist_gradient_boosting__refit | sW | 1 | 1.0000 |

**Feature-group ablation (HistGradientBoosting, seed 42)**

| Group | Features | PR-AUC, Portscan vs benign | Portscan recall | Recall, no scans in training | FPR, all benign | FPR, lookalike benign |
|---|---|---|---|---|---|---|
| primary | 77 | 0.9980 | 1.0000 | 0.5067 | 0.15908 | 0.04598 |
| with_destination_port | 78 | 0.9993 | 1.0000 | 0.0100 | 0.17507 | 0.01213 |
| strict | 74 | 0.9997 | 1.0000 | 0.0009 | 0.16825 | 0.04470 |
| no_protocol | 76 | 0.9996 | 1.0000 | 0.5067 | 0.16974 | 0.04566 |
| no_timing | 47 | 0.9535 | 1.0000 | 0.0039 | 0.14444 | 0.07088 |
| timing_only | 30 | 0.9985 | 0.9997 | 0.0009 | 0.04110 | 0.00128 |

**Single columns separating Portscan from lookalike benign flows**

Flows: 162,196, of which Portscan: 159,064.

| Column | Separation |
|---|---|
| Flow IAT Mean | 0.9994 |
| Fwd Packets/s | 0.9994 |
| Flow Packets/s | 0.9994 |
| Bwd Packets/s | 0.9994 |
| Flow IAT Max | 0.9993 |
| Flow Duration | 0.9993 |
| Flow IAT Min | 0.9859 |
| RST Flag Count | 0.9788 |
| Bwd RST Flags | 0.9755 |
| Fwd Packet Length Min | 0.9646 |
| Bwd Packet Length Min | 0.9646 |
| Packet Length Min | 0.9646 |

Non-timing columns above 0.9: `['ACK Flag Count', 'Bwd Header Length', 'Bwd Packet Length Max', 'Bwd Packet Length Mean', 'Bwd Packet Length Min', 'Bwd RST Flags', 'FWD Init Win Bytes', 'Fwd Header Length', 'Fwd Packet Length Max', 'Fwd Packet Length Mean', 'Fwd Packet Length Min', 'Fwd Seg Size Min', 'Packet Length Max', 'Packet Length Mean', 'Packet Length Min', 'Protocol', 'RST Flag Count', 'SYN Flag Count', 'Subflow Bwd Bytes', 'Subflow Fwd Bytes', 'Total Length of Bwd Packet', 'Total Length of Fwd Packet']`

**How many benign flows the pattern overlap involves**

`{'portscan_flows': 159064, 'true_benign_flows': 1581058, 'portscan_patterns': 33, 'shared_patterns': 8, 'portscan_flows_in_shared_patterns': 158293, 'benign_flows_in_shared_patterns': 16778, 'top_shared_patterns': [{'portscan_flows': 79853, 'benign_flows': 1115}, {'portscan_flows': 77942, 'benign_flows': 14}, {'portscan_flows': 484, 'benign_flows': 3}, {'portscan_flows': 6, 'benign_flows': 3}, {'portscan_flows': 3, 'benign_flows': 623}, {'portscan_flows': 3, 'benign_flows': 86}, {'portscan_flows': 1, 'benign_flows': 1}, {'portscan_flows': 1, 'benign_flows': 14933}]}`

**Latency check**

`{'fast_threshold_microseconds': 100, 'portscan': {'flows': 159064, 'fast': 155833, 'fast_share': 0.9796874214152794}, 'benign_two_packet_tcp': {'flows': 5400, 'fast': 644, 'fast_share': 0.11925925925925926}, 'benign_two_packet_tcp_internal': {'flows': 0, 'fast': 0, 'fast_share': None}, 'lookalike_internal': {'flows': 21, 'fast': 0, 'fast_share': 0.0}, 'lookalike_external': {'flows': 3111, 'fast': 0, 'fast_share': 0.0}, 'benign_all': {'flows': 292318, 'fast': 2713, 'fast_share': 0.009280988512510349}}`

**Duration and hosts**

Portscan: `{'flows': 159064, 'duration_p10_us': 21.0, 'duration_median_us': 47.0, 'duration_p90_us': 76.0, 'top_sources': {'172.16.0.1': 159064}, 'top_destinations': {'192.168.10.50': 159064}}`

Lookalike benign: `{'flows': 3132, 'duration_p10_us': 16325.0, 'duration_median_us': 28715.0, 'duration_p90_us': 94212.9, 'top_sources': {'192.168.10.19': 1297, '192.168.10.17': 1161, '192.168.10.16': 280}, 'top_destinations': {'207.210.46.249': 181, '144.217.164.10': 168, '198.100.147.178': 150}}`

**Permutation importance on Portscan and lookalike benign flows**

Sample: 30,000 rows, PR-AUC 1.0000.

| Feature | PR-AUC drop |
|---|---|
| Flow IAT Min | 0.0001 |
| Bwd Packet Length Mean | 0.0001 |
| Flow Duration | 0.0000 |
| Fwd Header Length | 0.0000 |
| Bwd Packet Length Min | 0.0000 |
| FIN Flag Count | 0.0000 |
| RST Flag Count | 0.0000 |
| FWD Init Win Bytes | 0.0000 |
| Active Min | 0.0000 |
| Fwd Packets/s | 0.0000 |
| Flow IAT Max | 0.0000 |
| Flow Bytes/s | 0.0000 |

**Time-blocked binary detection**

| Model | Label | Flows | Flagged share |
|---|---|---|---|
| majority_class | Portscan | 20,069 | 0.0000 |
| majority_class | Infiltration - Portscan | 16,244 | 0.0000 |
| single_feature | Portscan | 20,069 | 0.0018 |
| single_feature | Infiltration - Portscan | 16,244 | 0.0000 |
| logistic_regression | Portscan | 20,069 | 0.9955 |
| logistic_regression | Infiltration - Portscan | 16,244 | 0.9854 |
| random_forest | Portscan | 20,069 | 0.9999 |
| random_forest | Infiltration - Portscan | 16,244 | 1.0000 |
| hist_gradient_boosting | Portscan | 20,069 | 0.9996 |
| hist_gradient_boosting | Infiltration - Portscan | 16,244 | 0.9999 |
| isolation_forest | Portscan | 20,069 | 0.0002 |
| isolation_forest | Infiltration - Portscan | 16,244 | 0.0000 |

**Time-blocked multiclass**

| Model | Precision | Recall | F1 | Predicted as |
|---|---|---|---|---|
| majority_class | 0.0000 | 0.0000 | 0.0000 | {'BENIGN': 20069} |
| single_feature | 0.8263 | 0.9872 | 0.8996 | {'BENIGN': 1, 'DoS GoldenEye': 59, 'DoS Hulk': 32, 'DoS Slowhttptest': 5, 'DoS Slowloris': 135, 'Infiltration - Portscan': 24, 'Portscan': 19813} |
| logistic_regression | 0.8458 | 0.9511 | 0.8954 | {'BENIGN': 53, 'Botnet': 35, 'DDoS': 14, 'Infiltration - Portscan': 879, 'Portscan': 19088} |
| random_forest | 0.9370 | 0.9446 | 0.9408 | {'BENIGN': 69, 'DDoS': 12, 'Infiltration - Portscan': 1031, 'Portscan': 18957} |
| hist_gradient_boosting | 0.9371 | 0.9442 | 0.9407 | {'BENIGN': 83, 'Infiltration - Portscan': 1036, 'Portscan': 18950} |
