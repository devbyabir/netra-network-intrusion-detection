# Milestone 5 Scoring v2 Result Tables

**Generated file: do not edit.** Created by the `report` stage of `nids.review.run`.

These tables are a separate version. M5's original results are preserved in `results/m5/` and
`docs/m5_result_tables.md`. Friday is development and diagnostic data. The 1% target is a
provisional project target, pending verification against the instructor's guideline and the
approved proposal.

Rates are means over seeds, with standard deviation when there is more than one seed.

- **Dataset-labelled Benign FPR:** flagged / dataset-labelled benign.
- **Attempted/Ambiguous alert rate:** flagged / attempted flows.
- **Combined non-attack alert rate:** flagged / (dataset-labelled benign + attempted). This equals
  M5's "FPR overall" under the primary policy, and it is not a conventional FPR.
- **Overall alert rate:** flagged / all flows. This depends on how many attacks the data holds.
- **TCP-specific FPR:** flagged / dataset-labelled benign TCP flows. M5's TCP figure is the TCP
  combined non-attack alert rate, which also counts Attempted flows.

Category names describe dataset labels only. No PCAP was inspected.

Lookalike scope: 1,129 is the whole-week count, and 130 is its Friday subset. Friday sub-rows show
130, and those flows stay under Dataset-labelled Benign. All 644 reverse flows are on Friday.
Training labels did not change.

Coverage: the second reproducibility gate tested 33 of 287 jobs, including all 23 Logistic
Regression jobs. All 276 binary jobs reproduced identically across two full v2 runs. The 11
multiclass jobs were not rescored.


Jobs: 276 binary jobs. Multiclass jobs were not rescored.

## Headline rates, 1% provisional target

| Split | Model | Seeds | Dataset-labelled Benign FPR | Attempted/Ambiguous alert rate | Combined non-attack alert rate | Overall alert rate | Dataset-labelled Attack recall | Most flows tied with threshold |
|---|---|---|---|---|---|---|---|---|
| friday_calibrated | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 547262 |
| friday_calibrated | single_feature | 3 | 0.00824 ± 0.00000 | 0.0000 ± 0.0000 | 0.00813 ± 0.00000 | 0.1781 ± 0.0000 | 0.3730 ± 0.0000 | 178976 |
| friday_calibrated | logistic_regression | 1 | 0.00007 | 0.0000 | 0.00006 | 0.0602 | 0.1291 | 0 |
| friday_calibrated | random_forest | 3 | 0.01198 ± 0.00179 | 0.9583 ± 0.0004 | 0.02515 ± 0.00177 | 0.4786 ± 0.0015 | 0.9985 ± 0.0012 | 9 |
| friday_calibrated | hist_gradient_boosting | 3 | 0.01034 ± 0.00123 | 0.5541 ± 0.4148 | 0.01790 ± 0.00657 | 0.4739 ± 0.0039 | 0.9966 ± 0.0009 | 284 |
| friday_calibrated | isolation_forest | 3 | 0.01424 ± 0.00026 | 0.0000 ± 0.0000 | 0.01404 ± 0.00026 | 0.0328 ± 0.0423 | 0.0544 ± 0.0906 | 1 |
| friday_holdout | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 547262 |
| friday_holdout | single_feature | 3 | 0.00154 ± 0.00000 | 0.0000 ± 0.0000 | 0.00152 ± 0.00000 | 0.0009 ± 0.0000 | 0.0001 ± 0.0000 | 3949 |
| friday_holdout | logistic_regression | 1 | 0.00769 | 0.0000 | 0.00759 | 0.1780 | 0.3734 | 0 |
| friday_holdout | random_forest | 3 | 0.01185 ± 0.00291 | 0.4503 ± 0.1721 | 0.01795 ± 0.00471 | 0.4737 ± 0.0022 | 0.9963 ± 0.0009 | 180 |
| friday_holdout | hist_gradient_boosting | 3 | 0.00983 ± 0.00099 | 0.4227 ± 0.3660 | 0.01557 ± 0.00563 | 0.3210 ± 0.0172 | 0.6711 ± 0.0304 | 3 |
| friday_holdout | isolation_forest | 3 | 0.01276 ± 0.00031 | 0.0000 ± 0.0000 | 0.01258 ± 0.00031 | 0.0094 ± 0.0025 | 0.0058 ± 0.0051 | 0 |
| time_blocked_gap120 | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 413432 |
| time_blocked_gap120 | single_feature | 3 | 0.00272 ± 0.00461 | 0.0001 ± 0.0002 | 0.00270 ± 0.00457 | 0.1055 ± 0.0046 | 0.5145 ± 0.0046 | 55791 |
| time_blocked_gap120 | logistic_regression | 1 | 0.00581 | 0.0004 | 0.00576 | 0.2010 | 0.9779 | 0 |
| time_blocked_gap120 | random_forest | 3 | 0.00700 ± 0.00032 | 0.1427 ± 0.0006 | 0.00807 ± 0.00032 | 0.2073 ± 0.0003 | 0.9997 ± 0.0000 | 0 |
| time_blocked_gap120 | hist_gradient_boosting | 3 | 0.00683 ± 0.00038 | 0.1546 ± 0.0158 | 0.00800 ± 0.00041 | 0.2072 ± 0.0003 | 0.9998 ± 0.0000 | 0 |
| time_blocked_gap120 | isolation_forest | 3 | 0.01094 ± 0.00048 | 0.0003 ± 0.0004 | 0.01086 ± 0.00048 | 0.0128 ± 0.0030 | 0.0205 ± 0.0144 | 0 |
| random | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 419694 |
| random | single_feature | 1 | 0.00009 | 0.0000 | 0.00009 | 0.1212 | 0.5028 | 66032 |
| random | logistic_regression | 1 | 0.00840 | 0.2071 | 0.00992 | 0.2468 | 0.9935 | 1 |
| random | random_forest | 1 | 0.00954 | 0.0575 | 0.00991 | 0.2484 | 1.0000 | 0 |
| random | hist_gradient_boosting | 1 | 0.00739 | 0.1224 | 0.00826 | 0.2471 | 1.0000 | 570 |
| random | isolation_forest | 1 | 0.01060 | 0.0000 | 0.01051 | 0.0189 | 0.0455 | 0 |

## Headline rates, 0.1% provisional target

| Split | Model | Seeds | Dataset-labelled Benign FPR | Attempted/Ambiguous alert rate | Combined non-attack alert rate | Overall alert rate | Dataset-labelled Attack recall | Most flows tied with threshold |
|---|---|---|---|---|---|---|---|---|
| friday_calibrated | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 547262 |
| friday_calibrated | single_feature | 3 | 0.00016 ± 0.00000 | 0.0000 ± 0.0000 | 0.00015 ± 0.00000 | 0.0007 ± 0.0000 | 0.0013 ± 0.0000 | 86890 |
| friday_calibrated | logistic_regression | 1 | 0.00001 | 0.0000 | 0.00001 | 0.0009 | 0.0020 | 0 |
| friday_calibrated | random_forest | 3 | 0.00052 ± 0.00041 | 0.0222 ± 0.0047 | 0.00082 ± 0.00047 | 0.4632 ± 0.0006 | 0.9934 ± 0.0008 | 0 |
| friday_calibrated | hist_gradient_boosting | 3 | 0.00053 ± 0.00004 | 0.1183 ± 0.0102 | 0.00217 ± 0.00015 | 0.4635 ± 0.0008 | 0.9925 ± 0.0019 | 0 |
| friday_calibrated | isolation_forest | 3 | 0.00136 ± 0.00015 | 0.0000 ± 0.0000 | 0.00134 ± 0.00015 | 0.0008 ± 0.0001 | 0.0001 ± 0.0001 | 0 |
| friday_holdout | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 547262 |
| friday_holdout | single_feature | 3 | 0.00000 ± 0.00000 | 0.0000 ± 0.0000 | 0.00000 ± 0.00000 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 480 |
| friday_holdout | logistic_regression | 1 | 0.00169 | 0.0000 | 0.00166 | 0.1748 | 0.3734 | 0 |
| friday_holdout | random_forest | 3 | 0.00136 ± 0.00015 | 0.0011 ± 0.0018 | 0.00135 ± 0.00017 | 0.3664 ± 0.0866 | 0.7849 ± 0.1858 | 0 |
| friday_holdout | hist_gradient_boosting | 3 | 0.00080 ± 0.00006 | 0.0000 ± 0.0000 | 0.00079 ± 0.00006 | 0.1747 ± 0.0003 | 0.3740 ± 0.0006 | 0 |
| friday_holdout | isolation_forest | 3 | 0.00101 ± 0.00005 | 0.0000 ± 0.0000 | 0.00099 ± 0.00005 | 0.0006 ± 0.0000 | 0.0001 ± 0.0000 | 0 |
| time_blocked_gap120 | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 413432 |
| time_blocked_gap120 | single_feature | 3 | 0.00006 ± 0.00000 | 0.0000 ± 0.0000 | 0.00006 ± 0.00000 | 0.0703 ± 0.0564 | 0.3497 ± 0.2809 | 55791 |
| time_blocked_gap120 | logistic_regression | 1 | 0.00021 | 0.0000 | 0.00021 | 0.0069 | 0.0336 | 1 |
| time_blocked_gap120 | random_forest | 3 | 0.00030 ± 0.00005 | 0.0253 ± 0.0431 | 0.00049 ± 0.00033 | 0.2002 ± 0.0006 | 0.9945 ± 0.0016 | 541 |
| time_blocked_gap120 | hist_gradient_boosting | 3 | 0.00020 ± 0.00002 | 0.0251 ± 0.0429 | 0.00039 ± 0.00032 | 0.1995 ± 0.0005 | 0.9916 ± 0.0010 | 0 |
| time_blocked_gap120 | isolation_forest | 3 | 0.00087 ± 0.00007 | 0.0000 ± 0.0000 | 0.00087 ± 0.00007 | 0.0011 ± 0.0001 | 0.0021 ± 0.0007 | 0 |
| random | majority_class | 1 | 0.00000 | 0.0000 | 0.00000 | 0.0000 | 0.0000 | 419694 |
| random | single_feature | 1 | 0.00009 | 0.0000 | 0.00009 | 0.1212 | 0.5028 | 66032 |
| random | logistic_regression | 1 | 0.00091 | 0.0033 | 0.00093 | 0.2300 | 0.9519 | 0 |
| random | random_forest | 1 | 0.00088 | 0.0058 | 0.00092 | 0.2415 | 1.0000 | 3 |
| random | hist_gradient_boosting | 1 | 0.00070 | 0.0234 | 0.00087 | 0.2415 | 1.0000 | 0 |
| random | isolation_forest | 1 | 0.00116 | 0.0000 | 0.00115 | 0.0010 | 0.0004 | 0 |

## Rates against the 1% provisional target

Each cell gives the mean, then how many seeds were at or under 1%. These are separate measures, and no single one of them is the project's FPR. The target was not consistently achieved on Friday.

| Split | Model | Combined non-attack alert rate | Dataset-labelled Benign FPR | TCP-specific FPR | TCP combined non-attack alert rate (M5's TCP figure) |
|---|---|---|---|---|---|
| friday_calibrated | logistic_regression | 0.006% (1 of 1) | 0.007% (1 of 1) | 0.013% (1 of 1) | 0.013% (1 of 1) |
| friday_calibrated | random_forest | 2.515% (0 of 3) | 1.198% (1 of 3) | 2.889% (0 of 3) | 6.541% (0 of 3) |
| friday_calibrated | hist_gradient_boosting | 1.790% (0 of 3) | 1.034% (1 of 3) | 2.310% (0 of 3) | 4.396% (0 of 3) |
| friday_calibrated | isolation_forest | 1.404% (0 of 3) | 1.424% (0 of 3) | 2.851% (0 of 3) | 2.739% (0 of 3) |
| friday_holdout | logistic_regression | 0.759% (1 of 1) | 0.769% (1 of 1) | 2.230% (0 of 1) | 2.143% (0 of 1) |
| friday_holdout | random_forest | 1.795% (0 of 3) | 1.185% (1 of 3) | 3.355% (0 of 3) | 4.993% (0 of 3) |
| friday_holdout | hist_gradient_boosting | 1.557% (1 of 3) | 0.983% (2 of 3) | 2.845% (0 of 3) | 4.394% (0 of 3) |
| friday_holdout | isolation_forest | 1.258% (0 of 3) | 1.276% (0 of 3) | 2.583% (0 of 3) | 2.482% (0 of 3) |
| time_blocked_gap120 | logistic_regression | 0.576% (1 of 1) | 0.581% (1 of 1) | 1.591% (0 of 1) | 1.558% (0 of 1) |
| time_blocked_gap120 | random_forest | 0.807% (3 of 3) | 0.700% (3 of 3) | 1.829% (0 of 3) | 2.097% (0 of 3) |
| time_blocked_gap120 | hist_gradient_boosting | 0.800% (3 of 3) | 0.683% (3 of 3) | 1.795% (0 of 3) | 2.089% (0 of 3) |
| time_blocked_gap120 | isolation_forest | 1.086% (0 of 3) | 1.094% (0 of 3) | 2.242% (0 of 3) | 2.194% (0 of 3) |

## Protocol-wise rates, 1% provisional target

| Split | Model | Protocol | Dataset-labelled Benign flows | Confidence | Dataset-labelled Benign FPR | Attempted flows | Attempted/Ambiguous alert rate | Dataset-labelled Attack flows | Recall |
|---|---|---|---|---|---|---|---|---|---|
| friday_calibrated | logistic_regression | TCP | 99,444 |  | 0.00013 | 4,067 | 0.0000 | 254,919 | 0.1291 |
| friday_calibrated | logistic_regression | UDP | 188,656 | LOW: recall | 0.00000 | 0 | n/a | 1 | 0.0000 |
| friday_calibrated | logistic_regression | ICMP | 151 | LOW: recall | 0.03974 | 0 | n/a | 24 | 0.7083 |
| friday_calibrated | random_forest | TCP | 99,444 |  | 0.02889 ± 0.00518 | 4,067 | 0.9583 ± 0.0004 | 254,919 | 0.9985 ± 0.0012 |
| friday_calibrated | random_forest | UDP | 188,656 | LOW: recall | 0.00248 ± 0.00014 | 0 | n/a | 1 | 0.0000 ± 0.0000 |
| friday_calibrated | random_forest | ICMP | 151 | LOW: recall | 0.73951 ± 0.25831 | 0 | n/a | 24 | 1.0000 ± 0.0000 |
| friday_calibrated | hist_gradient_boosting | TCP | 99,444 |  | 0.02310 ± 0.00394 | 4,067 | 0.5541 ± 0.4148 | 254,919 | 0.9967 ± 0.0009 |
| friday_calibrated | hist_gradient_boosting | UDP | 188,656 | LOW: recall | 0.00355 ± 0.00120 | 0 | n/a | 1 | 0.3333 ± 0.5774 |
| friday_calibrated | hist_gradient_boosting | ICMP | 151 | LOW: recall | 0.08830 ± 0.00382 | 0 | n/a | 24 | 0.7083 ± 0.0000 |
| friday_calibrated | isolation_forest | TCP | 99,444 |  | 0.02851 ± 0.00203 | 4,067 | 0.0000 ± 0.0000 | 254,919 | 0.0544 ± 0.0906 |
| friday_calibrated | isolation_forest | UDP | 188,656 | LOW: recall | 0.00663 ± 0.00067 | 0 | n/a | 1 | 0.0000 ± 0.0000 |
| friday_calibrated | isolation_forest | ICMP | 151 | LOW: recall | 0.13245 ± 0.00000 | 0 | n/a | 24 | 0.0000 ± 0.0000 |
| friday_holdout | logistic_regression | TCP | 99,444 |  | 0.02230 | 4,067 | 0.0000 | 254,919 | 0.3735 |
| friday_holdout | logistic_regression | UDP | 188,656 | LOW: recall | 0.00000 | 0 | n/a | 1 | 0.0000 |
| friday_holdout | logistic_regression | ICMP | 151 | LOW: recall | 0.00000 | 0 | n/a | 24 | 0.0000 |
| friday_holdout | random_forest | TCP | 99,444 |  | 0.03355 ± 0.00807 | 4,067 | 0.4503 ± 0.1721 | 254,919 | 0.9964 ± 0.0009 |
| friday_holdout | random_forest | UDP | 188,656 | LOW: recall | 0.00033 ± 0.00017 | 0 | n/a | 1 | 0.0000 ± 0.0000 |
| friday_holdout | random_forest | ICMP | 151 | LOW: recall | 0.10375 ± 0.06699 | 0 | n/a | 24 | 0.3611 ± 0.1049 |
| friday_holdout | hist_gradient_boosting | TCP | 99,444 |  | 0.02845 ± 0.00284 | 4,067 | 0.4227 ± 0.3660 | 254,919 | 0.6712 ± 0.0304 |
| friday_holdout | hist_gradient_boosting | UDP | 188,656 | LOW: recall | 0.00001 ± 0.00001 | 0 | n/a | 1 | 0.0000 ± 0.0000 |
| friday_holdout | hist_gradient_boosting | ICMP | 151 | LOW: recall | 0.00662 ± 0.00662 | 0 | n/a | 24 | 0.0000 ± 0.0000 |
| friday_holdout | isolation_forest | TCP | 99,444 |  | 0.02583 ± 0.00246 | 4,067 | 0.0000 ± 0.0000 | 254,919 | 0.0058 ± 0.0051 |
| friday_holdout | isolation_forest | UDP | 188,656 | LOW: recall | 0.00579 ± 0.00081 | 0 | n/a | 1 | 0.0000 ± 0.0000 |
| friday_holdout | isolation_forest | ICMP | 151 | LOW: recall | 0.11038 ± 0.03824 | 0 | n/a | 24 | 0.0000 ± 0.0000 |
| time_blocked_gap120 | logistic_regression | TCP | 117,967 |  | 0.01591 | 2,598 | 0.0004 | 82,949 | 0.9787 |
| time_blocked_gap120 | logistic_regression | UDP | 209,621 | LOW: recall | 0.00001 | 0 | n/a | 62 | 0.0000 |
| time_blocked_gap120 | logistic_regression | ICMP | 198 | LOW: recall | 0.11616 | 0 | n/a | 37 | 0.8108 |
| time_blocked_gap120 | random_forest | TCP | 117,967 |  | 0.01829 ± 0.00088 | 2,598 | 0.1427 ± 0.0006 | 82,949 | 0.9997 ± 0.0000 |
| time_blocked_gap120 | random_forest | UDP | 209,621 | LOW: recall | 0.00033 ± 0.00012 | 0 | n/a | 62 | 0.9839 ± 0.0000 |
| time_blocked_gap120 | random_forest | ICMP | 198 | LOW: recall | 0.34007 ± 0.09640 | 0 | n/a | 37 | 1.0000 ± 0.0000 |
| time_blocked_gap120 | hist_gradient_boosting | TCP | 117,967 |  | 0.01795 ± 0.00097 | 2,598 | 0.1546 ± 0.0158 | 82,949 | 0.9999 ± 0.0000 |
| time_blocked_gap120 | hist_gradient_boosting | UDP | 209,621 | LOW: recall | 0.00036 ± 0.00007 | 0 | n/a | 62 | 0.9462 ± 0.0093 |
| time_blocked_gap120 | hist_gradient_boosting | ICMP | 198 | LOW: recall | 0.23737 ± 0.00000 | 0 | n/a | 37 | 0.8108 ± 0.0000 |
| time_blocked_gap120 | isolation_forest | TCP | 117,967 |  | 0.02242 ± 0.00171 | 2,598 | 0.0003 ± 0.0004 | 82,949 | 0.0205 ± 0.0144 |
| time_blocked_gap120 | isolation_forest | UDP | 209,621 | LOW: recall | 0.00440 ± 0.00026 | 0 | n/a | 62 | 0.0000 ± 0.0000 |
| time_blocked_gap120 | isolation_forest | ICMP | 198 | LOW: recall | 0.10101 ± 0.00000 | 0 | n/a | 37 | 0.0000 ± 0.0000 |
| random | logistic_regression | TCP | 116,293 |  | 0.02270 | 2,434 | 0.2071 | 101,028 | 0.9940 |
| random | logistic_regression | UDP | 199,779 | LOW: recall | 0.00000 | 0 | n/a | 51 | 0.0000 |
| random | logistic_regression | ICMP | 102 | LOW: recall | 0.15686 | 0 | n/a | 7 | 0.8571 |
| random | random_forest | TCP | 116,293 |  | 0.02197 | 2,434 | 0.0575 | 101,028 | 1.0000 |
| random | random_forest | UDP | 199,779 | LOW: recall | 0.00204 | 0 | n/a | 51 | 1.0000 |
| random | random_forest | ICMP | 102 | LOW: recall | 0.51961 | 0 | n/a | 7 | 1.0000 |
| random | hist_gradient_boosting | TCP | 116,293 |  | 0.01871 | 2,434 | 0.1224 | 101,028 | 1.0000 |
| random | hist_gradient_boosting | UDP | 199,779 | LOW: recall | 0.00058 | 0 | n/a | 51 | 0.9608 |
| random | hist_gradient_boosting | ICMP | 102 | LOW: recall | 0.43137 | 0 | n/a | 7 | 1.0000 |
| random | isolation_forest | TCP | 116,293 |  | 0.01922 | 2,434 | 0.0000 | 101,028 | 0.0455 |
| random | isolation_forest | UDP | 199,779 | LOW: recall | 0.00556 | 0 | n/a | 51 | 0.0000 |
| random | isolation_forest | ICMP | 102 | LOW: recall | 0.04902 | 0 | n/a | 7 | 0.0000 |

## Sub-rows of Dataset-labelled Benign

| Split | Model | Sub-row | Flows | Flagged, by seed | Flagged share |
|---|---|---|---|---|---|
| friday_calibrated | logistic_regression | Reverse | 644 | 1 | 0.0016 |
| friday_calibrated | logistic_regression | Lookalike, Friday subset of the whole-week count | 130 | 0 | 0.0000 |
| friday_calibrated | random_forest | Reverse | 644 | 592 / 644 / 51 | 0.6661 ± 0.5099 |
| friday_calibrated | random_forest | Lookalike, Friday subset of the whole-week count | 130 | 0 / 0 / 0 | 0.0000 ± 0.0000 |
| friday_calibrated | hist_gradient_boosting | Reverse | 644 | 503 / 290 / 377 | 0.6056 ± 0.1663 |
| friday_calibrated | hist_gradient_boosting | Lookalike, Friday subset of the whole-week count | 130 | 0 / 0 / 0 | 0.0000 ± 0.0000 |
| friday_calibrated | isolation_forest | Reverse | 644 | 1 / 1 / 1 | 0.0016 ± 0.0000 |
| friday_calibrated | isolation_forest | Lookalike, Friday subset of the whole-week count | 130 | 0 / 0 / 0 | 0.0000 ± 0.0000 |
| friday_holdout | logistic_regression | Reverse | 644 | 1 | 0.0016 |
| friday_holdout | logistic_regression | Lookalike, Friday subset of the whole-week count | 130 | 0 | 0.0000 |
| friday_holdout | random_forest | Reverse | 644 | 631 / 631 / 631 | 0.9798 ± 0.0000 |
| friday_holdout | random_forest | Lookalike, Friday subset of the whole-week count | 130 | 0 / 0 / 0 | 0.0000 ± 0.0000 |
| friday_holdout | hist_gradient_boosting | Reverse | 644 | 2 / 2 / 2 | 0.0031 ± 0.0000 |
| friday_holdout | hist_gradient_boosting | Lookalike, Friday subset of the whole-week count | 130 | 0 / 0 / 0 | 0.0000 ± 0.0000 |
| friday_holdout | isolation_forest | Reverse | 644 | 1 / 1 / 1 | 0.0016 ± 0.0000 |
| friday_holdout | isolation_forest | Lookalike, Friday subset of the whole-week count | 130 | 0 / 0 / 0 | 0.0000 ± 0.0000 |

## Lookalike definitions and scope

Milestones used three definitions. The M4 and M5 documents call the third one "lookalike benign". Use each number only with its own definition and scope.

| Definition | Whole week | Friday test rows |
|---|---|---|
| Two dominant patterns, excluding Attempted (M3, v2 sub-rows) | 1,129 (week) | 130 |
| Any pattern shared with scans, excluding Attempted (M3) | 16,778 (week) | 3,132 |
| Any shared pattern, including Attempted (M4 and M5) | 18,650 (week) | 3,132 |

## Training scenarios

| Split | Training scenario | Model | Dataset-labelled Benign FPR | Attempted/Ambiguous alert rate | Combined non-attack alert rate | Dataset-labelled Attack recall |
|---|---|---|---|---|---|---|
| friday_calibrated | attempted_category_specific | hist_gradient_boosting | 0.01027 ± 0.00114 | 0.6863 ± 0.5414 | 0.01968 ± 0.00862 | 0.9961 ± 0.0016 |
| friday_calibrated | attempted_category_specific | logistic_regression | 0.00005 | 0.0000 | 0.00005 | 0.0834 |
| friday_calibrated | attempted_category_specific | random_forest | 0.01168 ± 0.00072 | 0.9571 ± 0.0018 | 0.02483 ± 0.00069 | 0.9998 ± 0.0000 |
| time_blocked_gap120 | attempted_category_specific | hist_gradient_boosting | 0.00636 ± 0.00095 | 0.7324 ± 0.0109 | 0.01207 ± 0.00098 | 0.9997 ± 0.0001 |
| time_blocked_gap120 | attempted_category_specific | logistic_regression | 0.00626 | 0.5647 | 0.01065 | 0.9788 |
| time_blocked_gap120 | attempted_category_specific | random_forest | 0.00691 ± 0.00015 | 0.7154 ± 0.0012 | 0.01248 ± 0.00016 | 0.9996 ± 0.0000 |
| friday_calibrated | attempted_excluded | hist_gradient_boosting | 0.00947 ± 0.00211 | n/a | 0.00947 ± 0.00211 | 0.9941 ± 0.0039 |
| friday_calibrated | attempted_excluded | logistic_regression | 0.00007 | n/a | 0.00007 | 0.1128 |
| friday_calibrated | attempted_excluded | random_forest | 0.01241 ± 0.00062 | n/a | 0.01241 ± 0.00062 | 0.9994 ± 0.0008 |
| time_blocked_gap120 | attempted_excluded | hist_gradient_boosting | 0.00822 ± 0.00016 | n/a | 0.00822 ± 0.00016 | 0.9998 ± 0.0001 |
| time_blocked_gap120 | attempted_excluded | logistic_regression | 0.00576 | n/a | 0.00576 | 0.9778 |
| time_blocked_gap120 | attempted_excluded | random_forest | 0.00759 ± 0.00005 | n/a | 0.00759 ± 0.00005 | 0.9998 ± 0.0001 |
| friday_calibrated | primary | hist_gradient_boosting | 0.01034 ± 0.00123 | 0.5541 ± 0.4148 | 0.01790 ± 0.00657 | 0.9966 ± 0.0009 |
| friday_calibrated | primary | logistic_regression | 0.00007 | 0.0000 | 0.00006 | 0.1291 |
| friday_calibrated | primary | random_forest | 0.01198 ± 0.00179 | 0.9583 ± 0.0004 | 0.02515 ± 0.00177 | 0.9985 ± 0.0012 |
| time_blocked_gap120 | primary | hist_gradient_boosting | 0.00683 ± 0.00038 | 0.1546 ± 0.0158 | 0.00800 ± 0.00041 | 0.9998 ± 0.0000 |
| time_blocked_gap120 | primary | logistic_regression | 0.00581 | 0.0004 | 0.00576 | 0.9779 |
| time_blocked_gap120 | primary | random_forest | 0.00700 ± 0.00032 | 0.1427 ± 0.0006 | 0.00807 ± 0.00032 | 0.9997 ± 0.0000 |

## Portscan reporting rule: which condition fired

Predeclared project reporting rule, not a general scientific definition. A row is experimental if a headline measure exceeds its budget, or if Portscan recall falls by more than half at ten times the threshold. Counts are jobs under the primary policy that hold Portscan flows, without the majority-class baseline.

When ten times the threshold reaches 1.0, recall falls to zero by construction for scores that stop at 1.0, so that recall condition says little. Isolation Forest scores are not probabilities, and the rule was not designed around them.

This rule is kept unchanged for reproducibility. It is a conservative experimental label, and it is not a reliable ranking mechanism. A row that passes it is not evidence of general-purpose scan detection.

| Target | Jobs | Experimental | Budget only | Recall only | Both | Over budget on the TCP measure alone | Recall halved, x10 at score ceiling | Recall halved, x10 below ceiling |
|---|---|---|---|---|---|---|---|---|
| 1% | 150 | 150 | 91 | 8 | 51 | 68 | 33 | 26 |
| 0.1% | 150 | 133 | 45 | 33 | 55 | 47 | 70 | 18 |

## Portscan reporting status, 1% provisional target

| Experiment | Split | Model | Features | Portscan flows | Recall | Recall, threshold x10 | Seeds experimental | Measures over budget | Seeds with recall halved | Threshold x10 reaches score ceiling |
|---|---|---|---|---|---|---|---|---|---|---|
| core | friday_calibrated | hist_gradient_boosting | primary | 159,064 | 0.9990 ± 0.0012 | 0.9953 ± 0.0014 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| core | friday_calibrated | isolation_forest | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 2 of 3 | yes |
| core | friday_calibrated | logistic_regression | primary | 159,064 | 0.0109 | 0.0000 | 1 of 1 | none | 1 of 1 | yes |
| core | friday_calibrated | random_forest | primary | 159,064 | 1.0000 ± 0.0000 | 0.9944 ± 0.0010 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| core | friday_calibrated | single_feature | primary | 159,064 | 0.0005 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| core | friday_holdout | hist_gradient_boosting | primary | 159,064 | 0.4775 ± 0.0488 | 0.1384 ± 0.2380 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 2 of 3 |  |
| core | friday_holdout | isolation_forest | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 2 of 3 | yes |
| core | friday_holdout | logistic_regression | primary | 159,064 | 0.0005 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| core | friday_holdout | random_forest | primary | 159,064 | 0.9984 ± 0.0014 | 0.1941 ± 0.2647 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| core | friday_holdout | single_feature | primary | 159,064 | 0.0002 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | none | 3 of 3 | yes |
| core | random | hist_gradient_boosting | primary | 31,813 | 1.0000 | 1.0000 | 1 of 1 | m5_historical_tcp_fpr | 0 of 1 |  |
| core | random | isolation_forest | primary | 31,813 | 0.0000 | 0.0000 | 1 of 1 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 1 | yes |
| core | random | logistic_regression | primary | 31,813 | 0.9994 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| core | random | random_forest | primary | 31,813 | 1.0000 | 1.0000 | 1 of 1 | m5_historical_tcp_fpr | 0 of 1 |  |
| core | random | single_feature | primary | 31,813 | 0.0003 | 0.0000 | 1 of 1 | none | 1 of 1 | yes |
| core | time_blocked_gap120 | hist_gradient_boosting | primary | 20,069 | 0.9996 ± 0.0000 | 0.9993 ± 0.0002 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| core | time_blocked_gap120 | isolation_forest | primary | 20,069 | 0.0001 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 1 of 3 | yes |
| core | time_blocked_gap120 | logistic_regression | primary | 20,069 | 0.9956 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| core | time_blocked_gap120 | random_forest | primary | 20,069 | 0.9998 ± 0.0001 | 0.9972 ± 0.0004 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| core | time_blocked_gap120 | single_feature | primary | 20,069 | 0.0021 ± 0.0005 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | friday_calibrated | hist_gradient_boosting | no_timing | 159,064 | 0.4947 ± 0.0003 | 0.4919 ± 0.0017 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_calibrated | hist_gradient_boosting | strict | 159,064 | 0.9971 ± 0.0042 | 0.9920 ± 0.0116 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_calibrated | hist_gradient_boosting | timing_only | 159,064 | 0.9985 ± 0.0014 | 0.9948 ± 0.0034 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_calibrated | hist_gradient_boosting | with_destination_port | 159,064 | 0.9999 ± 0.0001 | 0.9976 ± 0.0005 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_calibrated | random_forest | no_timing | 159,064 | 0.9956 ± 0.0017 | 0.4907 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| feature_ablation | friday_calibrated | random_forest | strict | 159,064 | 1.0000 ± 0.0000 | 0.9954 ± 0.0028 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_calibrated | random_forest | timing_only | 159,064 | 0.9998 ± 0.0001 | 0.3050 ± 0.4358 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 2 of 3 | yes |
| feature_ablation | friday_calibrated | random_forest | with_destination_port | 159,064 | 1.0000 ± 0.0000 | 0.9945 ± 0.0024 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_holdout | hist_gradient_boosting | no_timing | 159,064 | 0.0008 ± 0.0001 | 0.0006 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_holdout | hist_gradient_boosting | strict | 159,064 | 0.0009 ± 0.0001 | 0.0008 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_holdout | hist_gradient_boosting | timing_only | 159,064 | 0.0009 ± 0.0001 | 0.0008 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_holdout | hist_gradient_boosting | with_destination_port | 159,064 | 0.0054 ± 0.0040 | 0.0018 ± 0.0010 | 3 of 3 | m5_historical_tcp_fpr | 2 of 3 |  |
| feature_ablation | friday_holdout | random_forest | no_timing | 159,064 | 0.0021 ± 0.0019 | 0.0006 ± 0.0001 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 1 of 3 |  |
| feature_ablation | friday_holdout | random_forest | strict | 159,064 | 0.9980 ± 0.0009 | 0.0006 ± 0.0001 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| feature_ablation | friday_holdout | random_forest | timing_only | 159,064 | 0.6829 ± 0.4497 | 0.0000 ± 0.0001 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | friday_holdout | random_forest | with_destination_port | 159,064 | 0.9996 ± 0.0003 | 0.1685 ± 0.2906 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 2 of 3 |  |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | no_timing | 20,069 | 0.9997 ± 0.0000 | 0.9997 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | strict | 20,069 | 0.9997 ± 0.0000 | 0.9976 ± 0.0003 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | timing_only | 20,069 | 0.9992 ± 0.0006 | 0.3310 ± 0.5734 | 3 of 3 | m5_historical_tcp_fpr | 2 of 3 | yes |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | with_destination_port | 20,069 | 0.9999 ± 0.0000 | 0.9991 ± 0.0005 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | time_blocked_gap120 | random_forest | no_timing | 20,069 | 0.9997 ± 0.0000 | 0.6602 ± 0.5718 | 3 of 3 | m5_historical_tcp_fpr | 1 of 3 | yes |
| feature_ablation | time_blocked_gap120 | random_forest | strict | 20,069 | 0.9997 ± 0.0000 | 0.9973 ± 0.0001 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | time_blocked_gap120 | random_forest | timing_only | 20,069 | 0.9994 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | time_blocked_gap120 | random_forest | with_destination_port | 20,069 | 0.9998 ± 0.0001 | 0.9974 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| gap_sensitivity | time_blocked_gap0 | hist_gradient_boosting | primary | 31,814 | 0.9997 | 0.9996 | 1 of 1 | m5_historical_tcp_fpr | 0 of 1 |  |
| gap_sensitivity | time_blocked_gap300 | hist_gradient_boosting | primary | 9,019 | 0.9999 | 0.9999 | 1 of 1 | m5_historical_tcp_fpr | 0 of 1 |  |
| gap_sensitivity | time_blocked_gap600 | hist_gradient_boosting | primary | 9,016 | 0.9999 | 0.9989 | 1 of 1 | m5_historical_tcp_fpr | 0 of 1 |  |
| leave_family_out | leave_out_portscan | hist_gradient_boosting | primary | 159,064 | 0.0013 ± 0.0000 | 0.0010 ± 0.0002 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| leave_family_out | leave_out_portscan | isolation_forest | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 1 of 3 | yes |
| leave_family_out | leave_out_portscan | logistic_regression | primary | 159,064 | 0.0009 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| leave_family_out | leave_out_portscan | random_forest | primary | 159,064 | 0.9965 ± 0.0012 | 0.0007 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| protocol_ablation | friday_calibrated | hist_gradient_boosting | primary_no_protocol | 159,064 | 0.9989 ± 0.0010 | 0.9957 ± 0.0011 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| protocol_ablation | friday_calibrated | logistic_regression | primary_no_protocol | 159,064 | 0.0036 | 0.0000 | 1 of 1 | none | 1 of 1 | yes |
| protocol_ablation | friday_calibrated | random_forest | primary_no_protocol | 159,064 | 1.0000 ± 0.0000 | 0.9950 ± 0.0003 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| protocol_ablation | friday_holdout | hist_gradient_boosting | primary_no_protocol | 159,064 | 0.4775 ± 0.0488 | 0.1384 ± 0.2380 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 2 of 3 |  |
| protocol_ablation | friday_holdout | logistic_regression | primary_no_protocol | 159,064 | 0.0005 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| protocol_ablation | friday_holdout | random_forest | primary_no_protocol | 159,064 | 0.9966 ± 0.0030 | 0.0023 ± 0.0030 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| protocol_ablation | time_blocked_gap120 | hist_gradient_boosting | primary_no_protocol | 20,069 | 0.9995 ± 0.0000 | 0.9993 ± 0.0002 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| protocol_ablation | time_blocked_gap120 | logistic_regression | primary_no_protocol | 20,069 | 0.9947 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| protocol_ablation | time_blocked_gap120 | random_forest | primary_no_protocol | 20,069 | 0.9997 ± 0.0000 | 0.9971 ± 0.0001 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |

## Portscan reporting status, 0.1% provisional target

| Experiment | Split | Model | Features | Portscan flows | Recall | Recall, threshold x10 | Seeds experimental | Measures over budget | Seeds with recall halved | Threshold x10 reaches score ceiling |
|---|---|---|---|---|---|---|---|---|---|---|
| core | friday_calibrated | hist_gradient_boosting | primary | 159,064 | 0.9927 ± 0.0031 | 0.9653 ± 0.0145 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| core | friday_calibrated | isolation_forest | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 | yes |
| core | friday_calibrated | logistic_regression | primary | 159,064 | 0.0017 | 0.0000 | 1 of 1 | none | 1 of 1 | yes |
| core | friday_calibrated | random_forest | primary | 159,064 | 0.9942 ± 0.0012 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 | yes |
| core | friday_calibrated | single_feature | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0 of 3 | none | 0 of 3 | yes |
| core | friday_holdout | hist_gradient_boosting | primary | 159,064 | 0.0015 ± 0.0010 | 0.0007 ± 0.0001 | 3 of 3 | m5_historical_tcp_fpr | 1 of 3 |  |
| core | friday_holdout | isolation_forest | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 | yes |
| core | friday_holdout | logistic_regression | primary | 159,064 | 0.0005 | 0.0000 | 1 of 1 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 1 of 1 | yes |
| core | friday_holdout | random_forest | primary | 159,064 | 0.6599 ± 0.2977 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| core | friday_holdout | single_feature | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 0 of 3 | none | 0 of 3 | yes |
| core | random | hist_gradient_boosting | primary | 31,813 | 1.0000 | 1.0000 | 1 of 1 | m5_historical_tcp_fpr | 0 of 1 |  |
| core | random | isolation_forest | primary | 31,813 | 0.0000 | 0.0000 | 1 of 1 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 1 | yes |
| core | random | logistic_regression | primary | 31,813 | 0.9812 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| core | random | random_forest | primary | 31,813 | 1.0000 | 0.0000 | 1 of 1 | m5_historical_tcp_fpr | 1 of 1 | yes |
| core | random | single_feature | primary | 31,813 | 0.0003 | 0.0000 | 1 of 1 | none | 1 of 1 | yes |
| core | time_blocked_gap120 | hist_gradient_boosting | primary | 20,069 | 0.9966 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| core | time_blocked_gap120 | isolation_forest | primary | 20,069 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 | yes |
| core | time_blocked_gap120 | logistic_regression | primary | 20,069 | 0.0000 | 0.0000 | 0 of 1 | none | 0 of 1 | yes |
| core | time_blocked_gap120 | random_forest | primary | 20,069 | 0.9974 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| core | time_blocked_gap120 | single_feature | primary | 20,069 | 0.0012 ± 0.0010 | 0.0000 ± 0.0000 | 2 of 3 | none | 2 of 3 | yes |
| feature_ablation | friday_calibrated | hist_gradient_boosting | no_timing | 159,064 | 0.4907 ± 0.0000 | 0.4907 ± 0.0000 | 0 of 3 | none | 0 of 3 |  |
| feature_ablation | friday_calibrated | hist_gradient_boosting | strict | 159,064 | 0.9121 ± 0.1440 | 0.8456 ± 0.1510 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_calibrated | hist_gradient_boosting | timing_only | 159,064 | 0.2027 ± 0.3486 | 0.0000 ± 0.0000 | 2 of 3 | dataset_labelled_benign_fpr | 2 of 3 | yes |
| feature_ablation | friday_calibrated | hist_gradient_boosting | with_destination_port | 159,064 | 0.9956 ± 0.0009 | 0.9917 ± 0.0009 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_calibrated | random_forest | no_timing | 159,064 | 0.4907 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | none | 3 of 3 | yes |
| feature_ablation | friday_calibrated | random_forest | strict | 159,064 | 0.9947 ± 0.0031 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | friday_calibrated | random_forest | timing_only | 159,064 | 0.5038 ± 0.0395 | 0.0000 ± 0.0000 | 3 of 3 | none | 3 of 3 | yes |
| feature_ablation | friday_calibrated | random_forest | with_destination_port | 159,064 | 0.9960 ± 0.0011 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | friday_holdout | hist_gradient_boosting | no_timing | 159,064 | 0.0006 ± 0.0000 | 0.0005 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_holdout | hist_gradient_boosting | strict | 159,064 | 0.0007 ± 0.0001 | 0.0006 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_holdout | hist_gradient_boosting | timing_only | 159,064 | 0.0008 ± 0.0000 | 0.0006 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 |  |
| feature_ablation | friday_holdout | hist_gradient_boosting | with_destination_port | 159,064 | 0.0012 ± 0.0008 | 0.0006 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 1 of 3 |  |
| feature_ablation | friday_holdout | random_forest | no_timing | 159,064 | 0.0006 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| feature_ablation | friday_holdout | random_forest | strict | 159,064 | 0.0006 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| feature_ablation | friday_holdout | random_forest | timing_only | 159,064 | 0.0007 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | friday_holdout | random_forest | with_destination_port | 159,064 | 0.6693 ± 0.2760 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | no_timing | 20,069 | 0.9917 ± 0.0016 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | strict | 20,069 | 0.6633 ± 0.5744 | 0.0000 ± 0.0000 | 2 of 3 | none | 2 of 3 | yes |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | timing_only | 20,069 | 0.0000 ± 0.0001 | 0.0000 ± 0.0000 | 1 of 3 | none | 1 of 3 | yes |
| feature_ablation | time_blocked_gap120 | hist_gradient_boosting | with_destination_port | 20,069 | 0.9968 ± 0.0014 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | time_blocked_gap120 | random_forest | no_timing | 20,069 | 0.9918 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | time_blocked_gap120 | random_forest | strict | 20,069 | 0.9935 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| feature_ablation | time_blocked_gap120 | random_forest | timing_only | 20,069 | 0.9457 ± 0.0094 | 0.0000 ± 0.0000 | 3 of 3 | none | 3 of 3 | yes |
| feature_ablation | time_blocked_gap120 | random_forest | with_destination_port | 20,069 | 0.9968 ± 0.0009 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| gap_sensitivity | time_blocked_gap0 | hist_gradient_boosting | primary | 31,814 | 0.9983 | 0.9973 | 1 of 1 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 1 |  |
| gap_sensitivity | time_blocked_gap300 | hist_gradient_boosting | primary | 9,019 | 0.9982 | 0.0000 | 1 of 1 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 1 of 1 | yes |
| gap_sensitivity | time_blocked_gap600 | hist_gradient_boosting | primary | 9,016 | 0.9858 | 0.0000 | 1 of 1 | none | 1 of 1 | yes |
| leave_family_out | leave_out_portscan | hist_gradient_boosting | primary | 159,064 | 0.0008 ± 0.0001 | 0.0007 ± 0.0000 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| leave_family_out | leave_out_portscan | isolation_forest | primary | 159,064 | 0.0000 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 0 of 3 | yes |
| leave_family_out | leave_out_portscan | logistic_regression | primary | 159,064 | 0.0005 | 0.0000 | 1 of 1 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 1 of 1 | yes |
| leave_family_out | leave_out_portscan | random_forest | primary | 159,064 | 0.0006 ± 0.0001 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |
| protocol_ablation | friday_calibrated | hist_gradient_boosting | primary_no_protocol | 159,064 | 0.9945 ± 0.0025 | 0.9661 ± 0.0105 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 0 of 3 |  |
| protocol_ablation | friday_calibrated | logistic_regression | primary_no_protocol | 159,064 | 0.0000 | 0.0000 | 0 of 1 | none | 0 of 1 | yes |
| protocol_ablation | friday_calibrated | random_forest | primary_no_protocol | 159,064 | 0.9947 ± 0.0013 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 | yes |
| protocol_ablation | friday_holdout | hist_gradient_boosting | primary_no_protocol | 159,064 | 0.0015 ± 0.0010 | 0.0007 ± 0.0001 | 3 of 3 | m5_historical_tcp_fpr | 1 of 3 |  |
| protocol_ablation | friday_holdout | logistic_regression | primary_no_protocol | 159,064 | 0.0005 | 0.0000 | 1 of 1 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 1 of 1 | yes |
| protocol_ablation | friday_holdout | random_forest | primary_no_protocol | 159,064 | 0.6487 ± 0.2105 | 0.0000 ± 0.0000 | 3 of 3 | dataset_labelled_benign_fpr, m5_historical_overall_fpr, m5_historical_tcp_fpr | 3 of 3 |  |
| protocol_ablation | time_blocked_gap120 | hist_gradient_boosting | primary_no_protocol | 20,069 | 0.9966 ± 0.0000 | 0.0000 ± 0.0000 | 3 of 3 | none | 3 of 3 | yes |
| protocol_ablation | time_blocked_gap120 | logistic_regression | primary_no_protocol | 20,069 | 0.0000 | 0.0000 | 0 of 1 | none | 0 of 1 | yes |
| protocol_ablation | time_blocked_gap120 | random_forest | primary_no_protocol | 20,069 | 0.9972 ± 0.0003 | 0.0000 ± 0.0000 | 3 of 3 | m5_historical_tcp_fpr | 3 of 3 | yes |

## Jobs whose counts changed from M5

1 of 276 jobs changed.

| Job | M5 FP | v2 FP | M5 TP | v2 TP | Within M5 tie bounds |
|---|---|---|---|---|---|
| leave_family_out__primary__leave_out_dos_and_ddos__random_forest__primary__seed43 | 2,618 | 2,438 | 264,872 | 264,872 | yes |

## Changed counts at every operating point

828 job and operating-point pairs compared. Each changed count is tested against the strict and inclusive counts at v2's own threshold, so flows tied with the threshold explain it only if it lies between them.

| Job | Point | M5 FP | v2 FP | `>` to `>=` at v2 threshold | Tie |
|---|---|---|---|---|---|
| feature_ablation__primary__time_blocked_gap120__random_forest__strict__seed42 | fpr_0.001 | 260 | 173 | 173 to 260 | yes |
| leave_family_out__primary__leave_out_botnet__random_forest__primary__seed42 | fpr_0.001 | 99 | 89 | 89 to 376 | yes |
| leave_family_out__primary__leave_out_dos_and_ddos__random_forest__primary__seed43 | fpr_0.01 | 2,618 | 2,438 | 2,438 to 2,618 | yes |
