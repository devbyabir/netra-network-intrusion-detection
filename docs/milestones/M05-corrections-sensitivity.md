# Milestone 5: M4 Corrections, Sensitivity and Robustness

**Status:** complete, awaiting independent review. M6 and the dashboard have not been started.
**Date:** 2026-11-05.
**Full tables:** `docs/m5_result_tables.md` (generated). **Raw results:** `results/m5/`.
**Checks:** `results/m5/evidence_checks.json`. M1 to M4 evidence is preserved unchanged.

Rates below are at the primary operating point: a threshold set for 1% false positives on the
calibration block's benign flows. Values are mean ± standard deviation over seeds 42, 43 and 44,
unless a seed is named. Logistic Regression and the majority baseline run once, because M4's three
seeds gave identical results.

## 1. Main findings

1. **The 1% budget still fails on Friday.** Calibration without refitting removes the worst M4
   failure (HistGradientBoosting 13.96% to 1.79%), but Random Forest barely moves (2.88% to
   2.52%). Only one model stays within budget on all three FPR measures on `friday_calibrated`,
   Logistic Regression, and it catches just 12.9% of attacks.
2. **The 0.9994 Portscan result is a timing effect, not scan knowledge.** With no scans in training,
   removing timing features takes Random Forest's Portscan recall from 0.9984 to 0.0021. Stretching
   scan timing by 10 cuts it from 0.9994 to 0.4312.
3. **HistGradientBoosting's 0.5 no-scan recall is fragile.** Its threshold is near 5.3 × 10^-8.
   Raising that tenfold cuts recall to 0.0009 and 0.0011 on two of three seeds.
4. **Generalization to unseen families is uneven.** Held-out DDoS is detected almost fully, but
   Botnet, brute force and web attacks are not, and results depend heavily on the model.
5. **Attempted flows account for about half of Random Forest's Friday false positives.** Confirmed
   benign FPR is 1.20%, against 2.52% overall.
6. **Forest scoring is not bit-for-bit repeatable at the threshold.** Thread order can move flows
   tied with the threshold. One row changed when scored again. See section 12.

No result here shows reliable general-purpose Portscan detection, and none is claimed.

## 2. Friday test reuse (read first)

Friday results were seen in M4, and `friday_calibrated` was designed after that. No Friday row was
used for fitting, selection or thresholds, and this is verified in section 4. But the design was
not blind, and Friday has now been evaluated twice. **Friday is no longer a clean final test set.**
Its results are evidence about behaviour, and a clean estimate would need new data.

## 3. Threshold calibration (item 2)

No M5 model chooses thresholds on its own training data, and no refit exists. Every result names
its method in `results/m5/evaluation/*.json`. All 16 splits are listed under "Threshold calibration
by split" in the tables.

| Split | Train | Thresholds from | Test |
|---|---|---|---|
| `friday_calibrated` | Mon-Wed and early Thursday | Final 25% of each Thursday group, after a 120 s gap | Friday |
| `friday_holdout` | Mon-Wed | All of Thursday, unseen in training | Friday |
| `time_blocked_gap120` | Early block of each group | Validation block, after the gap | Late block |
| `leave_out_<family>` | Time-blocked, without the family | Validation block, without the family | Family and benign test flows |
| `random` | Random rows | Random validation rows | Reference only |

**M4 refit against M5 calibrated, seed means.** Training data also differs, because refit models
saw all of Thursday, so this is not a pure measure of calibration.

| Model | Version | PR-AUC | Recall | F1 | FPR overall | FPR TCP |
|---|---|---:|---:|---:|---:|---:|
| Random Forest | M4 refit | 0.9998 | 0.9991 | 0.9833 | 0.02877 | 0.07468 |
| Random Forest | M5 calibrated | 0.9998 | 0.9985 | 0.9851 | 0.02515 | 0.06541 |
| HistGradientBoosting | M4 refit | 0.9995 | 0.9993 | 0.9257 | 0.13961 | 0.34738 |
| HistGradientBoosting | M5 calibrated | 0.9992 | 0.9966 | 0.9882 | 0.01790 | 0.04396 |
| Isolation Forest | M4 refit | 0.7640 | 0.0017 | 0.0033 | 0.01297 | 0.02418 |
| Isolation Forest | M5 calibrated | 0.7836 | 0.0544 | 0.0929 | 0.01404 | 0.02739 |

Logistic Regression also changed its parameter (`C` 0.01 to 1.0), so it is not comparable here. Its
recall fell from 0.9943 to 0.1291, and its FPR from 0.02406 to 0.00006. PR-AUC stayed at 0.9955, so
the ranking is good but the threshold does not transfer. The late-Thursday threshold is 0.9999942.

## 4. Frozen package (item 5)

`results/m5/evaluation_package.json` holds SHA-256 hashes of all 287 model files, the preprocessing
config, feature schema, dataset, split assignments, threshold and fit records, and experiment
config. Its own hash is `23af92bb7057107d...`.

- It verified before and after evaluation (`results/m5/package_verification.json`), and again after
  all later work.
- Thresholds for `friday_calibrated` and `friday_holdout` were recomputed for three models at seed
  42, from the models and calibration rows alone. All six match the saved values exactly.
- Training and calibration share 0 rows. Neither includes Friday.
- **Limit:** source code is not hashed, and there is no Git history. After freezing I added
  convergence recording for future tuning, the audit and checks stages, a report note, and a
  full-precision by-hour calculation. None changes a frozen item, and the package still verifies.

## 5. False-positive rates (item 3)

Budget: 1%. **FPR true benign** leaves out Attempted flows. Bold marks a failure of the seed mean.

| Split | Model | Recall | FPR overall | FPR true benign | FPR TCP |
|---|---|---:|---:|---:|---:|
| friday_calibrated | Logistic Regression | 0.1291 | 0.00006 | 0.00007 | 0.00013 |
| friday_calibrated | Random Forest | 0.9985 ± 0.0012 | **0.02515** | **0.01198** | **0.06541** |
| friday_calibrated | HistGradientBoosting | 0.9966 ± 0.0009 | **0.01790** | **0.01034** | **0.04396** |
| friday_calibrated | Isolation Forest | 0.0544 ± 0.0906 | **0.01404** | **0.01424** | **0.02739** |
| friday_calibrated | Single feature | 0.3730 | 0.00813 | 0.00824 | **0.02293** |
| friday_holdout | Logistic Regression | 0.3734 | 0.00759 | 0.00769 | **0.02143** |
| friday_holdout | Random Forest | 0.9963 ± 0.0009 | **0.01795** | **0.01185** | **0.04993** |
| friday_holdout | HistGradientBoosting | 0.6711 ± 0.0304 | **0.01557** | 0.00983 | **0.04394** |
| time_blocked_gap120 | Logistic Regression | 0.9779 | 0.00576 | 0.00581 | **0.01558** |
| time_blocked_gap120 | Random Forest | 0.9997 ± 0.0000 | 0.00807 | 0.00700 | **0.02097** |
| time_blocked_gap120 | HistGradientBoosting | 0.9998 ± 0.0000 | 0.00800 | 0.00683 | **0.02089** |

- **Thresholds met the budget on calibration rows,** never exceeding 1%, and then missed it on
  Friday. This points to a shift between days. It is not a calibration leak.
- **TCP fails nearly everywhere.** Part of this is expected: the budget is set over all benign
  flows, and UDP benign flows are rarely flagged, so false positives concentrate in TCP.
- **Per-seed results are in `evidence_checks.json`.** Random Forest's true-benign FPR on
  `friday_calibrated` was 1.303%, 1.300% and 0.991%.
- **Precision depends on prevalence.** Friday is 46.6% attack. For Random Forest at seed 42,
  precision would be 27.8% at 1% prevalence, and 3.7% at 0.1%.
- **Alert load:** that same run raised 7,656 false alerts on 292,318 benign Friday flows.
- True-benign FPR also varied by hour, at seed 42, from 0.78% to 2.37% for Random Forest (hours with
  over 10,000 benign flows). The cause was not investigated.

### Effect of Attempted Botnet flows

The primary policy labels Attempted flows benign, so flagging one counts as a false positive.

| Run (`friday_calibrated`) | False positives | Confirmed benign | Attempted flagged, of 4,067 |
|---|---:|---:|---:|
| Random Forest, seed 42 | 7,656 | 3,757 | 3,899 |
| Random Forest, seed 43 | 7,643 | 3,746 | 3,897 |
| Random Forest, seed 44 | 6,753 | 2,857 | 3,896 |
| HistGradientBoosting, seed 42 | 6,903 | 3,010 | 3,893 |
| HistGradientBoosting, seed 43 | 3,133 | 2,610 | 523 |
| HistGradientBoosting, seed 44 | 5,664 | 3,320 | 2,344 |

All of Friday's 4,067 Attempted flows are category 1. Port 8080's false-positive count equals the
Attempted count in each Random Forest run. HistGradientBoosting's overall FPR spread comes largely
from this one group.

*Inferred:* these are infected hosts trying to reach a closed controller port, as the dataset's
category describes. A flag may therefore be useful to an analyst, even though the approved policy
counts it as an error. PCAPs were not inspected.

| Scenario, Random Forest | `friday_calibrated` FPR overall | Recall | `time_blocked_gap120` FPR overall |
|---|---:|---:|---:|
| Primary | 0.02515 | 0.9985 | 0.00807 |
| Attempted excluded | 0.01241 | 0.9994 | 0.00759 |
| Categories 1 and 6 as attacks | 0.01168 | 0.9992 | 0.00809 |

On the common population without Attempted flows, F1 stays at 0.9925 to 0.9934 in all three, so the
label policy changes the reported FPR far more than the detector's behaviour.

Training exposure explains the pattern. In `time_blocked_gap120`, Random Forest trained with
Attempted flows as benign flags 0.2% of category 1. Trained without them, it flags 79.8%. Friday's
category 1 flows have no training examples under either policy, and 95.9% are flagged.

## 6. Logistic Regression correction (item 4)

M4's 7 non-converged fits used `max_iter` 200. M5 uses 2,000, and warnings are now kept.

- **All 23 final fits converged,** in 141 to 307 iterations, with 0 warnings.
- **All 12 tuning fits converged too,** in 31 to 307 iterations. The first M5 tuning run discarded
  these warnings, which I found before scoring Friday. `--stage tuning_audit` repeated tuning, and
  it reproduced the frozen choices with a score difference of exactly 0.0.
- **Scaling is verified by test:** `test_linear_features_are_scaled_on_training_rows`.
- M4's 7 fits are covered by 3 M5 fits, because M4's seeds were identical (F1 and macro F1 match to
  all printed digits).

| Fit | Metric | M4 (historical, not converged) | M5 (corrected) |
|---|---|---:|---:|
| Binary, random | F1 | 0.98112 | 0.98136 |
| Binary, random | PR-AUC | 0.99728 | 0.99723 |
| Binary, time-blocked | F1 | 0.97690 | 0.97752 |
| Binary, time-blocked | PR-AUC | 0.97108 | 0.97126 |
| Multiclass, time-blocked | Macro F1 | 0.83051 | 0.84287 |
| Multiclass, time-blocked | Balanced accuracy | 0.86866 | 0.87666 |

The effect is small for binary fits and larger for multiclass. M4 files are unchanged.

## 7. Validation stability (item 6)

Friday parameter selection now averages PR-AUC over three chronological windows, with no Friday row.

| Model | Wed window | Thu window | Late Thu window | Mean | Windows agreeing |
|---|---:|---:|---:|---:|---|
| Majority (base rate) | 0.3458 | 0.1988 | 0.1988 | 0.2478 | n/a |
| Random Forest (depth 20) | 0.3566 | 0.8469 | 1.0000 | 0.7345 | 2 of 3 |
| HistGradientBoosting (200 iterations) | 0.5005 | 0.2915 | 0.9996 | 0.5972 | 1 of 3 |
| Logistic Regression (C = 1.0) | 0.3835 | 0.1550 | 0.9329 | 0.4905 | 2 of 3 |
| Isolation Forest (4,096 samples) | 0.8689 | 0.4315 | 0.3975 | 0.5660 | 3 of 3 |

**Why validation PR-AUC is weak:** the first two windows contain only attack families absent from
training. Monday and Tuesday train on Patator only, then Wednesday tests DoS. So these windows
measure transfer to new families, and low scores are the honest result. Logistic Regression is
below the base rate on Thursday.

**The third window is not much better as a selector.** It is nearly saturated, because 17,942 of its
17,979 attacks are `Infiltration - Portscan`, and early Thursday's training rows contain the same
attack run. Class support for every window is under "Parameter selection" in the tables.

**Stability is limited:**

- The choice changed from M4 for HistGradientBoosting (100 to 200 iterations) and Logistic
  Regression (C 0.01 to 1.0). It stayed the same for the others.
- HistGradientBoosting's choice rests on the Wednesday window alone.
- Random Forest's margin is 0.006, and its Wednesday window is an exact tie.
- Selection uses seed 42 only, and each grid has two options.

As a disclosure, not a selection input: on `friday_holdout` at seed 42, M4's HistGradientBoosting
had PR-AUC 0.9716, and M5's has 0.9308. The choice was not revisited after seeing this.

## 8. Portscan (items 1 and 7)

The flow-based architecture is retained. No source-level aggregation was introduced.

### Reconciling 0.9994

M4's 0.9994 and its "unseen" 0.5067 describe **different models**. M4's wording did not make this
clear, and an addendum in `M04-baselines.md` now corrects it.

| Item | The 0.9994 result | The 0.5067 result |
|---|---|---|
| Model | Random Forest, depth 20, seed 42 | HistGradientBoosting, seed 42 (M4: 100 iterations) |
| Split | `friday_holdout`, train variant | Same |
| Features | Primary, 77 | Primary, 77 |
| Threshold | 0.02361, from Thursday benign | 9.4 × 10^-5, from Thursday benign |
| Evaluation population | All 159,064 Friday flows labelled `Portscan` | Same |
| Training exposure | 0 `Portscan` and 0 `Infiltration - Portscan` flows | Same |

Both figures reproduce: the M5 Random Forest run gives the identical count of 158,970 of 159,064,
and M5's HistGradientBoosting (200 iterations) gives 0.5064.

Pattern exposure on Friday's scans: 79,860 flows match a benign training pattern, 0 match an attack
training pattern, and 79,204 have an unseen pattern. "Unseen" is defined on the 47 non-timing
features, so timing can still separate flows that share a pattern. On unseen patterns, Random
Forest flags 79,126 of 79,204, and HistGradientBoosting flags 692.

### Seen against unseen scans

Portscan against benign flows, primary features:

| Split | Scan exposure in training | Random Forest | HistGradientBoosting | Logistic Regression |
|---|---|---:|---:|---:|
| `random` (reference) | Same run, shuffled | 1.0000 | 1.0000 | 0.9994 |
| `time_blocked_gap120` | Earlier part of same run | 0.9998 | 0.9996 | 0.9956 |
| `friday_calibrated` | Infiltration scans only | 1.0000 | 0.9990 | 0.0109 |
| `friday_holdout` | None | 0.9984 | 0.4775 | 0.0005 |
| `leave_out_portscan` | None, both scan labels held out | 0.9068 | 0.0030 | 0.0020 |

The last row covers 230,831 flows from both scan labels. On its unseen patterns, Random Forest's
recall is 0.6372 ± 0.0415.

Confusion counts for every split, feature set and model are in `docs/m5_result_tables.md`. These
are `friday_holdout` rows, and the counts are means over three seeds:

| Model and features | Recall (mean) | TP | FN | FP | TN |
|---|---:|---:|---:|---:|---:|
| Random Forest, primary | 0.9984 | 158,815 | 249 | 5,246 | 287,072 |
| Random Forest, no timing | 0.0021 | 336 | 158,728 | 3,552 | 288,766 |
| Random Forest, timing only | 0.6829 ± 0.4497 | 108,628 | 50,436 | 1,422 | 290,896 |
| Random Forest, strict | 0.9980 | 158,751 | 313 | 5,061 | 287,257 |
| HistGradientBoosting, primary | 0.4775 | 75,957 | 83,107 | 4,552 | 287,766 |
| HistGradientBoosting, strict | 0.0009 | 142 | 158,922 | 3,614 | 288,704 |

### Feature configurations

| Set | Count | Definition |
|---|---:|---|
| `reference` | 83 | All flow features |
| `primary` | 77 | No `Dst Port`, ICMP or 3 redundant features |
| `primary_no_protocol` | 76 | Primary without `Protocol` |
| `strict` | 74 | Primary without `FWD Init Win Bytes`, `Bwd Init Win Bytes`, `Fwd Seg Size Min` |
| `with_destination_port` | 78 | Primary with `Dst Port` |
| `no_timing` | 47 | Primary without the 30 timing features |
| `timing_only` | 30 | Only the 30 timing features |

### What the detection depends on

- **Random Forest without scans depends on timing.** Removing timing leaves recall at 0.0021, and
  timing alone gives an unstable 0.6829 ± 0.4497. TCP fingerprints are not needed: strict gives
  0.9980.
- **HistGradientBoosting without scans depends on TCP fingerprints.** Strict gives 0.0009. Only `sT`
  connect scans are caught (80,203 of 80,207 at seed 42), and no `sS` scans (0 of 58,444).
- **After seeing Infiltration scans,** Random Forest no longer needs timing (no timing gives 0.9956).
  HistGradientBoosting partly does (0.4947).

| Timing stretched by | x1 | x10 | x100 | x1000 |
|---|---:|---:|---:|---:|
| `friday_holdout`, Random Forest | 0.9994 | 0.4312 | 0.0107 | 0.0042 |
| `friday_holdout`, HistGradientBoosting | 0.5064 | 0.5025 | 0.0218 | 0.0028 |
| `friday_calibrated`, Random Forest | 1.0000 | 1.0000 | 0.9936 | 0.5206 |
| `friday_calibrated`, HistGradientBoosting | 0.9998 | 0.6180 | 0.0701 | 0.0038 |

Stretching is a rough approximation: seed 42, every duration and rate scaled evenly, which a real
network would not do. M4's measured median Portscan duration is 47 µs.

*Inferred:* in this capture, scan flows are unusually fast, which suggests a short network path. A
scanner further away, or a slow scan, would probably not look like this. PCAPs were not inspected,
so the cause is not confirmed.

**Threshold fragility.** On `friday_holdout`, HistGradientBoosting's Portscan recall by threshold:

| Seed | Threshold | Recall | Threshold x10 | Threshold x100 |
|---|---:|---:|---:|---:|
| 42 | 5.3 × 10^-8 | 0.5064 | 0.4131 | 0.0008 |
| 43 | 6.5 × 10^-8 | 0.5050 | 0.0009 | 0.0009 |
| 44 | 5.4 × 10^-8 | 0.4212 | 0.0011 | 0.0008 |

Random Forest is also working at low scores: its threshold is 0.024 and its median scan score 0.13,
well below a majority vote. At the 0.1% budget, recall across all attacks falls to 0.7849 ± 0.1858.

**Conclusion.** These models detect the Portscan traffic in this dataset, under its timing and TCP
characteristics. That is not reliable general-purpose Portscan detection.

## 9. Sensitivity results (item 9)

**Protocol ablation.** Effect is negligible. Random Forest's `friday_calibrated` FPR is 0.02515 with
`Protocol`, and 0.02513 without. `friday_holdout` HistGradientBoosting rows are identical with and
without it. This is genuine: the models contain 0 splits on `Protocol`, and scores differ by 0.0.
UDP results on Friday cannot be judged, with only 1 UDP attack flow. There are 62 in the
time-blocked test.

**Protocol 0 sensitivity.** Including those flows has little effect. Random Forest F1 is 0.9851
and 0.9855 on `friday_calibrated`, and 0.9840 in both on `time_blocked_gap120`.
HistGradientBoosting's `friday_calibrated` recall moves from 0.9966 to 0.9877 ± 0.0116. Evaluation
populations differ slightly, by 295 rows on Friday.

**Reverse-flow sensitivity.** Evaluation-only: the 644 flows stay in training and keep their labels.
Removing them lowers Random Forest's FPR from 0.02515 to 0.02373 on `friday_calibrated`, and from
0.01795 to 0.01582 on `friday_holdout`. Their flagged count varies widely by seed (592, 644 and 51
on `friday_calibrated`).

**Feature ablation, all attacks.**

| Features | RF `friday_calibrated` F1 | RF `friday_holdout` F1 | RF time-blocked F1 | HGB `friday_holdout` F1 |
|---|---:|---:|---:|---:|
| Primary | 0.9851 | 0.9880 | 0.9840 | 0.7944 |
| Strict | 0.9854 | 0.9882 | 0.9845 | 0.5386 |
| With `Dst Port` | 0.9866 | 0.9876 | 0.9837 | 0.5448 |
| No timing | 0.9841 | 0.5404 | 0.9849 | 0.5399 |
| Timing only | 0.9094 | 0.7429 | 0.9818 | 0.4786 |

`Dst Port` gives no clear benefit, so leaving it out costs little. Time-blocked results barely change
with any feature set, which suggests that split is too easy to reveal these dependencies.

**Gap sensitivity** (HistGradientBoosting, one seed). F1 is 0.9883, 0.9842 (three seeds), 0.9755 and
0.9353 at gaps of 0, 120, 300 and 600 s. FPR stays between 0.00745 and 0.00815. Precision falls with
the gap, which is consistent with fewer attack rows in the test block, so these rows are not directly
comparable. The 300 s split fails class representation for GoldenEye, as M3 recorded.

**Multiclass** (`time_blocked_gap120`). Macro F1 is 0.8928 ± 0.0080 for Random Forest, 0.8887 ± 0.0032
for HistGradientBoosting and 0.8429 for Logistic Regression. The top two are within noise. The
weakest classes are DoS Slowhttptest (recall 0.31) and DoS Slowloris (0.56).

## 10. Leave one family out (item 9)

Recall on the held-out family. **Thresholds come from validation without that family.**

| Held-out family | Flows | Random Forest | HistGradientBoosting | Logistic Regression |
|---|---:|---:|---:|---:|
| DDoS | 95,144 | 1.0000 | 1.0000 | 0.9997 |
| DoS | 171,634 | 0.9911 ± 0.0024 | 0.7344 ± 0.0477 | 0.0302 |
| DoS and DDoS | 266,778 | 0.9789 ± 0.0248 | 0.9713 ± 0.0112 | 0.0635 |
| Portscan (both labels) | 230,831 | 0.9068 ± 0.0110 | 0.0030 ± 0.0001 | 0.0020 |
| Brute force | 6,933 | 0.5726 ± 0.0005 | 0.0519 ± 0.0010 | 0.0000 |
| Web attack | 104 | 0.5673 ± 0.2506 | 0.0385 ± 0.0096 | 0.0000 |
| Botnet | 736 | 0.1386 ± 0.1437 | 0.4769 ± 0.3789 | 0.0000 |
| Infiltration (**LOW**) | 36 | 0.8796 ± 0.0160 | 0.5370 ± 0.0578 | 0.0556 |
| Heartbleed (**LOW**) | 11 | 1.0000 | 1.0000 | 0.0000 |

- Overall FPR stayed under 1.1% throughout. FPR for the Portscan holdout is the highest.
- Random Forest generalizes best here, but Portscan's result carries the timing caveat of section 8.
- Heartbleed and Infiltration have too few flows to conclude anything.
- Web attack and Botnet results vary widely across seeds. Botnet flows flagged by Random Forest were
  224, 36 and 46 of 736.

The strong DDoS result does not show broad generalization: DoS Hulk remains in training, and the
joint holdout drops only slightly for tree models. Why is not established.

## 11. Robustness and explanation (item 9)

**Botnet instability persists.** On `friday_calibrated`, Random Forest flags 675, 389 and 47 of 736
Botnet flows, and HistGradientBoosting 91, 0 and 22. Attempted Botnet flows are flagged far more
consistently by Random Forest than confirmed Botnet flows. Botnet appears only on Friday, so these
are always unseen. `time_blocked_gap120` reaches 1.000 because earlier flows from the same run are
in training.

**Thresholds across seeds.** On `friday_calibrated`: Random Forest 0.0189 to 0.0207, and
HistGradientBoosting 2.6 × 10^-5 to 6.8 × 10^-5.

**Isolation Forest** is not useful at this budget. Recall on `friday_calibrated` is 0.1590, 0.0029 and
0.0013, with FPR above budget.

**SHAP (0.54.1).** Used on `friday_calibrated` and `friday_holdout`, seed 42, up to 400 flows per
group. An additivity check passed, with errors under 2 × 10^-13.

| Model on `friday_holdout` | Group | Timing share of attribution | Top features |
|---|---|---:|---|
| Random Forest | Portscan | 0.187 | Bwd Packet Length Std, Bwd Packet Length Mean, Flow Duration, Packet Length Std |
| HistGradientBoosting | Portscan | 0.166 | Bwd Packet Length Std, Fwd Seg Size Min, Fwd PSH Flags, Bwd Init Win Bytes |

**SHAP and ablation disagree, and ablation is the stronger evidence.** SHAP gives timing 18.7% of
Random Forest's attribution, yet removing timing removes the detection. SHAP describes credit for a
score relative to a baseline, while the decision here turns on a low threshold, and correlated
features share credit. HistGradientBoosting's output is in log odds and Random Forest's in
probability, so their shares are not comparable. SHAP rankings are descriptive only.

## 12. Scoring reproducibility

A full-precision audit scored all 276 binary jobs again from their frozen models.

- **0 jobs fell outside their tie bounds,** so every saved count is explained.
- **1 job changed:** `feature_ablation`, `time_blocked_gap120`, Random Forest, `no_timing`, seed 43.
  Saved false positives are 2,270, and the audit got 3,437.
- **Cause, tested directly:** four runs of that model gave 2,270, 2,270, 3,437 and 3,437. Exactly
  1,167 benign flows lie within 10^-15 of the threshold, and scores moved by 3.3 × 10^-16 between
  runs, because forest averaging order varies across threads. Single-threaded scoring gave 3,437.
- **88 jobs have tied flows.** Most ties are harmless, but the largest swings are:

| Job | Saved FP | Possible FP range | FPR swing |
|---|---:|---|---:|
| Protocol ablation, RF, `friday_holdout`, no `Protocol`, seed 42 | 5,237 | 5,237 to 8,108 | 0.98 points |
| Feature ablation, RF, `time_blocked_gap120`, `no_timing`, seed 43 | 2,270 | 2,270 to 3,437 | 0.35 points |
| Core, RF, `friday_holdout`, seed 43 | 5,743 | 5,743 to 5,923 | 0.06 points |

The range is an upper limit. HistGradientBoosting and the baselines also have ties, but none changed
on repeat, and single-feature ties are inherent in its coarse scores. Frozen results were not
altered, and the affected row remains as saved.

**Stored scores are float32,** while metrics used float64. In a first pass over the 234
primary-scenario jobs, 38 differed when stored scores were thresholded. At full precision 37 agreed,
and the other is the tie job above. So stored scores must not be thresholded. Analyses now rescore
from the models. The by-hour table came out identical, and the earlier copy is kept as
`analysis_float32_hours.json`.

## 13. Files created or modified

**Created:**

- `configs/m5.toml`, and `src/nids/experiments/` (`plan`, `package`, `runner`, `analysis`,
  `checks`, `report`, `run`).
- `tests/test_experiments.py`.
- `docs/milestones/M05-corrections-sensitivity.md`, and `docs/m5_result_tables.md` (generated).
- `results/m5/`, `models/m5/` (287 models, 198 MB).

**Modified:**

- Split code, its config and tests, to add `friday_calibrated`.
- `requirements.txt` (SHAP 0.54.1 pinned), for SHAP in M5.
- `README.md`, `docs/ROADMAP.md`, `docs/preprocessing_design.md`.
- `docs/milestones/M03-preprocessing-splits.md` (section 10, item 8: the 99.52% interpretation, two
  rare patterns, 157,795 scan flows, 1,129 confirmed benign matches).
- `docs/milestones/M04-baselines.md` (addendum only, history kept).

All 17 earlier split columns are row-for-row identical to the M4 archive.

## 14. Technical decisions

- **No refit anywhere.** One model is fitted, and thresholds come from a block it never saw.
- **Three selection windows,** to reduce reliance on Thursday alone. Section 7 shows its limits.
- **Audit stages read frozen items only.** Findings after freezing were reported, not fixed in place.
- **`max_iter` 2,000,** well above the 307 actually needed.
- **Logistic Regression runs once,** because M4 showed seeds make no difference.

## 15. Commands executed

```bash
.venv/Scripts/python -I -m nids.experiments.run --stage fit
.venv/Scripts/python -I -m nids.experiments.run --stage verify
.venv/Scripts/python -I -m nids.experiments.run --stage tuning_audit
.venv/Scripts/python -I -m nids.experiments.run --stage evaluate
.venv/Scripts/python -I -m nids.experiments.run --stage analysis
.venv/Scripts/python -I -m nids.experiments.run --stage checks
.venv/Scripts/python -I -m nids.experiments.run --stage report
.venv/Scripts/python -m pytest -q
.venv/Scripts/ruff check .
.venv/Scripts/ruff format --check .
```

| Stage | Elapsed | CPU | Peak memory |
|---|---:|---:|---:|
| Fit (287 fits, plus selection) | 8,489.0 s | 65,577.3 s | 9.69 GiB |
| Tuning audit | 564.5 s | 2,800.5 s | 8.65 GiB |
| Evaluate | 996.0 s | 2,279.1 s | 8.73 GiB |
| Analysis (final run) | 111.3 s | 185.1 s | 6.83 GiB |
| Checks (final run) | 639.2 s | 1,867.2 s | 8.83 GiB |

Stages are resumable. No keep-awake tool was used, and power settings were not changed.

## 16. Test results

- **Full suite:** 323 passed. Ruff check and format are clean.
- **Clean copy:** 323 passed in a copy without data, models, results or the virtual environment.
- **Earlier evidence:** M4 freeze and model hashes are unchanged, and the dataset hash matches.
- **Mutation checks:** 9 deliberate faults, run on a throwaway copy. All are now caught.
- **Three survived at first, which improved the tests:**
  - Thresholds taken from training rows survived, including a first new test, because tiny test
    data gives the same threshold either way. A row-recording test now catches it. The real-data
    check in section 4 had already confirmed the frozen thresholds.
  - The test-row gate had appeared to survive only because that run left out `test_models.py`.
  - Missing tuning convergence survived because a test looped over an empty dict. It now asserts
    the record exists.

## 17. Known issues

- **Friday is reused,** and the design was not blind (section 2).
- **The 1% budget fails on Friday** for every model with useful recall.
- **Forest scores are not repeatable at ties.** One saved row differs from a fresh run. Any fix
  changes frozen behaviour, so it needs approval.
- **Source code is not in the package,** and there is no Git history.
- **Selection is weak:** two options per grid, one seed, and windows that are saturated or measure
  only transfer.
- **Causes are inferred.** Latency and Attempted interpretations were not checked against PCAPs.
- **Timing stretch is synthetic and uniform.**
- **Botnet remains unstable.** Rare families have too little data to conclude much.
- **Count columns in generated tables are seed means,** and may be rounded.
- **One dataset, one lab.** Seeds capture model randomness only, not dataset uncertainty.
- **Proposal text and the instructor's document are still missing** from the workspace.

## 18. Items for independent review

1. Is Friday still acceptable as reported evidence, given its reuse? Should the report call it a
   development test, and rely on M8 lab traffic for a final check?
2. How should forest ties be handled from now on: single-threaded scoring, or rounding scores before
   thresholding? Should the affected rows be rerun?
3. Should Attempted category 1 stay benign in headline numbers, given the 2.52% and 1.17% FPRs?
4. Is 1% over all flows the right budget, or should the budget be set per protocol?
5. Is the Random Forest timing conclusion strong enough without PCAP inspection?
6. Is a low-score operating point acceptable for Portscan, or should the report treat these as
   non-detections?
7. Is the three-window selection acceptable, or should selection drop the saturated window?
8. Should M6 proceed with Random Forest as the demonstration model, given all the above?
