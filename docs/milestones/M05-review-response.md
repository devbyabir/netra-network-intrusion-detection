# Milestone 5 Review Response

**Status:** P0 to P5 **accepted** by the final independent review, with all 11 corrections
(section 11). M6 is authorized and has not started, M8 is untouched, and nothing is committed. This document holds every correction to M5. The M5 report, its result tables
and its selection records stay as they were saved.

**Evidence:**

| Item | Location |
|---|---|
| Protected evidence manifest (1,913 files) | `results/review/evidence_manifest.json`, copy in `docs/evidence/` |
| First gate, failed, unchanged | `results/review/tie_investigation.json` |
| Second gate, passed | `results/review/gate2_investigation.json` |
| Selection sensitivity | `results/selection_sensitivity/results.json` |
| Scoring v2, separate version | `results/m5_v2/`, hashed by `v2_package.json` |
| v2 tables | `docs/m5_v2_result_tables.md` |
| Scoring rules | `docs/scoring_semantics.md` |
| Allowed claims | `docs/claims_register.md` |

## 1. Review decisions and outcomes

| # | Decision | Outcome |
|---:|---|---|
| 1 | Reclassify Friday | Done. See section 7 |
| 2 | Keep M8 as prospective external validation | Done. No lab data exists, and M8 stays untouched until its protocol is frozen and verified |
| 3 | Investigate threshold ties | Done. Random Forest ties are real, and scoring is now fixed-order. See section 2 |
| 4 | Preserve M5, save corrections separately | Done. The manifest verified unchanged before and after every stage |
| 5 | Keep three categories separate | Done, using the dataset-labelled names |
| 6 | Report the rates separately | Done. See section 4 |
| 7 | Keep 1% as provisional, add protocol FPR | Done. The target still has no verified source |
| 8 | Random Forest Portscan is timing-dependent | Done. See section 5 |
| 9 | Report budget-violating points as experimental | Done, under the predeclared rule |
| 10 | Investigate the saturated window separately | Done. See `docs/selection_sensitivity.md` |
| 11 | Random Forest is not a final selection | Done. It is a provisional demonstration candidate, the review's updated wording |
| 12 | Propose a focused M6 | Scope revised by the review, in section 9. Not started |

## 2. Reproducibility gate

**First gate: failed.** Twelve jobs each ran 5 repeats at 1, 4 and all threads. Logistic Regression
gave one score array per thread setting. Work stopped, the failure was reported, and the record was
kept unchanged.

**Owner decision:** adopt the tested fixed-order Logistic Regression method, and rerun the full gate.

**Second gate: passed on 33 jobs, not on all 287.** It covered all 23 Logistic Regression jobs and 10
others. The remaining 254 jobs were not gate-tested.

| Coverage | Jobs |
|---|---:|
| Passed the second gate | 33 |
| Of those, Logistic Regression (22 binary, 1 multiclass) | 23 |
| Binary jobs reproduced identically across two full v2 runs | 276 |
| Multiclass jobs not rescored | 11 |
| All jobs in M5 | 287 |

| Requirement | Result |
|---|---|
| Separately identified method | `fixed_order_linear`, named in every v2 result |
| Feature order, coefficient order, intercept, dtype | Held on all 23 jobs at every thread setting |
| Agreement with scikit-learn | Float64, on test rows. Largest differences: 3.41 × 10^-13 on decision scores and 3.09 × 10^-14 on probabilities, against a 1e-12 tolerance fixed in advance. Basis in `docs/scoring_semantics.md` |
| Multiclass labels | 0 differ from the library |
| Thread count, row order, batch size | 1 distinct array in 15 runs on each of the 33 jobs; shuffling and both batch sizes changed nothing |
| Comparison rule | `score > threshold`, documented in `docs/scoring_semantics.md` |
| Rounding | None. Scores stay float64 |

Tolerances were written to `configs/scoring_review.toml` before the gate ran. The gate took 5,064 s.

## 3. Scoring v2

All 276 binary jobs were rescored from the frozen models, with thresholds recomputed from calibration
rows. Eleven multiclass jobs produce labels and have no thresholds, so they were not rescored.

| Check | Result |
|---|---|
| Two full runs, all threads and 4 threads | Identical hashes on all 276 jobs |
| Calibration FPR within budget | All 276 jobs at both budgets. Largest: 0.99999% and 0.09999% |
| Primary point, within M5 tie bounds | 276 of 276 |
| All points compared | 828 job and point pairs |
| Counts changed from M5 | 3 pairs, each explained by ties |

| Job | Point | M5 FP | v2 FP | `>` to `>=` at v2 threshold | Flows exactly tied |
|---|---|---:|---:|---|---:|
| `leave_out_dos_and_ddos`, RF, seed 43 | 1% | 2,618 | 2,438 | 2,438 to 2,618 | 180 |
| `strict`, `time_blocked_gap120`, RF, seed 42 | 0.1% | 260 | 173 | 173 to 260 | 87 |
| `leave_out_botnet`, RF, seed 42 | 0.1% | 99 | 89 | 89 to 376 | 287 |

True-positive counts did not change in any of the three. The first was predicted before v2 ran. The
two 0.1% changes were not, because M5's tie audit and the planned comparison covered only the primary
point. A wider check added during P3 found them. Each M5 count lies inside its tie range, so no
result changed for any reason other than ties.

M5's numbers remain the record of that run, and later work should use v2 numbers.

## 4. Category results

Primary policy, 1% provisional target, mean of 3 seeds. Friday is development and diagnostic data.

| Split | Model | Dataset-labelled Benign FPR | Attempted/Ambiguous alert rate | Combined non-attack alert rate | Overall alert rate | Attack recall |
|---|---|---:|---:|---:|---:|---:|
| `friday_calibrated` | Random Forest | 1.198% | 95.83% | 2.515% | 47.86% | 0.9985 |
| `friday_calibrated` | HistGradientBoosting | 1.034% | 55.41% | 1.790% | 47.39% | 0.9966 |
| `friday_holdout` | Random Forest | 1.185% | 45.03% | 1.795% | 47.37% | 0.9963 |
| `friday_holdout` | HistGradientBoosting | 0.983% | 42.27% | 1.557% | 32.10% | 0.6711 |
| `time_blocked_gap120` | Random Forest | 0.700% | 14.27% | 0.807% | 20.73% | 0.9997 |
| `time_blocked_gap120` | HistGradientBoosting | 0.683% | 15.46% | 0.800% | 20.72% | 0.9998 |

- **M5's headline Friday FPR mixed two things.** On `friday_calibrated`, Attempted flows are 1.4% of non-attack
  flows, yet they are 51% to 58% of Random Forest's non-attack alerts. Separating them moves its rate
  from 2.515% to 1.198%.
- **The 1% target was not consistently achieved on Friday.** The table below keeps the measures apart.
  No one of them is "the" FPR, and the answer depends on the measure, the split and the seed.
- **The two models' Friday FPR ranges overlap,** so these rates do not rank them.
- **TCP carries the problem.** M5's 6.541% TCP figure is reproduced exactly as the TCP combined rate.
  TCP-specific FPR, on dataset-labelled benign TCP flows alone, is 2.889% for Random Forest. No seed
  of either model reached 1% on a TCP measure, on any of these splits.
- **ICMP lead confirmed.** The 175 Friday ICMP flows are 151 `BENIGN` and 24 `Portscan`. Random Forest
  flagged 129, 67 and 139 of the 151 benign flows by seed, a mean rate of 73.95%, against 8.83% for
  HistGradientBoosting. These flows barely move the headline rate, but the behaviour was hidden in
  M5. The cause was not investigated.

**Measures against the 1% provisional target.** Each cell gives the mean, then the seeds at or under
1%. Friday results are preserved as they were measured.

| Split | Model | Combined non-attack alert rate | Dataset-labelled Benign FPR | TCP-specific FPR | TCP combined rate (M5's TCP figure) |
|---|---|---:|---:|---:|---:|
| `friday_calibrated` | Random Forest | 2.515% (0 of 3) | 1.198% (1 of 3) | 2.889% (0 of 3) | 6.541% (0 of 3) |
| `friday_calibrated` | HistGradientBoosting | 1.790% (0 of 3) | 1.034% (1 of 3) | 2.310% (0 of 3) | 4.396% (0 of 3) |
| `friday_holdout` | Random Forest | 1.795% (0 of 3) | 1.185% (1 of 3) | 3.355% (0 of 3) | 4.993% (0 of 3) |
| `friday_holdout` | HistGradientBoosting | 1.557% (1 of 3) | 0.983% (2 of 3) | 2.845% (0 of 3) | 4.394% (0 of 3) |
| `time_blocked_gap120` | Random Forest | 0.807% (3 of 3) | 0.700% (3 of 3) | 1.829% (0 of 3) | 2.097% (0 of 3) |
| `time_blocked_gap120` | HistGradientBoosting | 0.800% (3 of 3) | 0.683% (3 of 3) | 1.795% (0 of 3) | 2.089% (0 of 3) |

The Attempted/Ambiguous alert rate is a separate measure with no target, shown in the first table.
Logistic Regression reaches 1% on `friday_calibrated`, but with attack recall of only 0.1291, so a low
rate alone shows little. The v2 tables list all models.
The review calls the first column the overall non-attack alert rate. It is the same quantity as the
combined rate here, and as M5's "FPR overall".

**Sub-rows, kept under Dataset-labelled Benign. Training labels did not change.**

"Lookalike" has meant different things across milestones, so each number must keep its definition.
All counts below come from `results/m5_v2/lookalike_scope.json`.

| Definition | Whole week | Friday test rows | Used in |
|---|---:|---:|---|
| Two dominant scan patterns, excluding Attempted | **1,129 (week)** | **130** | M3, M5 section 13, these sub-rows |
| Any pattern shared with scans, excluding Attempted | 16,778 | 3,132 | M3, M4 |
| Any shared pattern, including Attempted | 18,650 | 3,132 | M4 and M5 "lookalike benign" results |

- **1,129 is the whole-week count, and 130 is its Friday subset.** The owner's decision named the
  whole-week count, so Friday sub-rows show 130. The check also confirmed the 157,795 scans.
- **M4's and M5's lookalike results use 3,132 flows, a different definition,** with a 400-flow sample
  for SHAP. Those frozen documents are unchanged, and their rates must not be compared with the
  130-flow sub-row.
- **None of the four tabulated models flagged any of the 130 Friday lookalikes,** at any seed on
  either Friday split.
- **All 644 reverse flows are on Friday.** Random Forest flagged 592, 644 and 51 by seed on
  `friday_calibrated`. That seed spread is large and unexplained.

## 5. Portscan reporting

The predeclared rule is this project's reporting criterion, not a general scientific definition. A
row is experimental if a headline FPR measure exceeds its budget, or if Portscan recall drops by more
than half when the threshold rises tenfold.

| Target | Jobs | Experimental | Budget only | Recall only | Both | TCP measure alone | Recall halved at score ceiling | Recall halved below ceiling |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1% | 150 | 150 | 91 | 8 | 51 | 68 | 33 | 26 |
| 0.1% | 150 | 133 | 45 | 33 | 55 | 47 | 70 | 18 |

**How to read this rule.** It is kept unchanged for reproducibility. It is a conservative experimental
label, not a reliable ranking mechanism, and passing it is not evidence of general-purpose scan
detection. Every 1% row is experimental, so at that target the rule does not separate rows. It is often triggered by the historical TCP measure alone, and that measure includes Attempted
flows. Where ten times the threshold reaches 1.0, recall falls to zero by construction, so that
trigger carries little information. The per-row tables mark those cases. Isolation Forest scores are
not probabilities, so the tenfold test means little there. The rule was applied as declared, and it
was not changed after seeing these results.

The informative rows are the ones below the ceiling:

| Row | Recall | Recall, threshold ×10 | Seeds with recall halved | Condition |
|---|---:|---:|---|---|
| `friday_holdout`, RF | 0.9984 | 0.1941 | 3 of 3 | Both |
| `leave_out_portscan`, RF | 0.9965 | 0.0007 | 3 of 3 | Both |
| `friday_holdout`, RF, `strict` | 0.9980 | 0.0006 | 3 of 3 | Both |
| `friday_holdout`, HGB | 0.4775 | 0.1384 | 2 of 3 | Both |
| `friday_calibrated`, RF | 1.0000 | 0.9944 | 0 of 3 | Budget only |

Random Forest catches most scans on `friday_holdout` only with very low scores, and removing timing
features leaves recall at 0.0021. At the 0.1% target its recall on that split falls to 0.6599 ±
0.2977. This supports "timing-dependent experimental evidence", and nothing stronger.

## 6. Errata to M5

M5 files stay unchanged, so these corrections live here.

| Where | M5 said or implied | Correction |
|---|---|---|
| M5 evidence summary | Ties move core rows by "at most about 0.1 point" | Largest non-baseline core row is 0.18 points (HGB, `random`). Largest on Friday is 0.10 (HGB). Random Forest's largest core row is 0.06 |
| M5 section 12 | "Largest swings" table reads as complete | It covers forests only. The baselines swing most (majority class 100%, single feature 6.84 points), because their scores are coarse |
| M5 section 12 | One job showed a tie flip | A second job also did: `leave_out_dos_and_ddos`, RF, seed 43 saved 2,618, the top of its 2,438 to 2,618 range |
| M5 sections 5 and 12 | "FPR overall" | This is the combined non-attack alert rate under the primary policy. It is not a conventional FPR |
| M5 section 2 and others | Friday described as a test set | Friday is development and diagnostic data. See section 7 |
| M5 section 7 | Parameters were selected on seed 42, with window agreement as the stability evidence | Seed stability was not shown. Random Forest's choice flips at seed 43, and HistGradientBoosting's at seed 44 under four of five rules |
| M5 section 7 | Late-Thursday validation scores near 1 | Inflated by the same attack run in training. Held-out PR-AUC falls from 1.0000 to 0.9544 for Random Forest, and 0.9996 to 0.4112 for HistGradientBoosting |
| M4 and M5 lookalike results | "Lookalike benign", 3,132 flows | A different definition from the 1,129 whole-week count and its 130 Friday subset. See section 4 |
| M5 sections 5 and 18 | The 1% budget | Provisional. No instructor or proposal source for it is in this workspace |
| M5 scoring | Saved thresholds and scores | Thread-ordered, so last-bit results depended on the run. Logistic Regression also varied with thread count. v2 replaces neither record, and gives a repeatable version |

## 7. Friday reclassification

Friday was reused across M4 and M5, and `friday_calibrated` was designed after M4's Friday results
were seen. v2 and the category tables are further looks at it. It is now a **development and
diagnostic evaluation**. It was never used to choose a model or threshold, but it no longer supports
an unbiased estimate of performance. Clean evaluation has to come from data not yet seen, which is the
role planned for M8.

## 8. Wording map

Code names stay, because renaming them would change hashed configs. `TEST` and `friday_holdout` in
code refer to the role of rows within a split, and they make no claim about independence.

| M5 wording | Use instead |
|---|---|
| Friday final test, Friday test set <!-- wording: quoted --> | Friday development and diagnostic evaluation |
| Confirmed Benign, true benign <!-- wording: quoted --> | Dataset-labelled Benign |
| Confirmed Attack <!-- wording: quoted --> | Dataset-labelled Attack |
| Attempted (in a rate) | Attempted/Ambiguous |
| FPR overall | Combined non-attack alert rate, with Dataset-labelled Benign FPR beside it |
| Overall alert rate | Unchanged: flagged share of all flows |
| Random Forest Portscan detection | Timing-dependent experimental evidence |
| Budget-violating Portscan point | Experimental, not operationally acceptable |
| Best model, selected model | Provisional demonstration candidate (Random Forest), not a final selection |
| 1% FPR budget | 1% provisional target |

`src/nids/review/wording.py` searches the living documents for retired wording, and a test runs it.
Frozen documents are not searched. Two older lines in `docs/preprocessing_design.md` use "confirmed"
for the M3 split design. They are listed as historical exceptions, because the owner's rule covers
new claims. A new use fails the check.

## 9. M6 scope, revised by the independent review

**Authorized, and not started.** This replaces the earlier "Independent Validation and Operational
Reliability" proposal. The ICMP investigation, the reverse-flow analysis and multi-seed stability are
mandatory.

| Work item | Purpose | Boundary |
|---|---|---|
| SHAP explainability | Explain the error groups below, using the frozen v2 models | M5's SHAP is not repeated without a specific new research question |
| Feature ablation | Test specific shortcut hypotheses | M5's ablation is not repeated without a specific new research question |
| ICMP false-positive investigation | Find why Random Forest flags 44% to 92% of benign ICMP flows on Friday | Labels, evidence and predictions stay as saved |
| Reverse-flow error analysis | Find why flagged reverse flows swing from 51 to 644 of 644 across seeds | Labels, evidence and predictions stay as saved |
| Portscan shortcut investigation | Test what Random Forest's Portscan scores rely on | No general-purpose scan detection claim |
| Multi-seed stability | Measure selection stability across seeds | **Training and validation data only.** Friday results never select models or features |
| Carefully qualified ATT&CK mapping | Map behaviour that the evidence shows | Each mapping checked against the framework itself |
| Security limitations | State what flow data and this dataset cannot show | Feeds the report and the claims register |

Friday stays development and diagnostic data throughout. Any correction to a label or a prediction
needs its own approval, and is saved as a separate version. Random Forest remains a provisional
demonstration candidate, not a final selection.

**Items moved out of M6, allocated by the final review:**

| Item | Milestone |
|---|---|
| M8 protocol freeze | M8 preparation gate |
| Lab readiness | M8 preparation gate |
| Sealed capture | M8, after the protocol is frozen |
| Flow extraction parity | M8 |
| Inference contract | M7 |
| Monitoring | M7 |

The M8 protocol must be frozen before the sealed capture is created. Known M8 limits stay: about
9,500 benign flows are needed to estimate a 1% FPR within ±0.2 points, a host-only network may share
the timing weakness, and the improved flow tool is documented through Docker, which the host lacks.

## 10. Open items

- Verify the 1% target against the instructor's guideline and the approved proposal. Neither is in
  this workspace.
- Decide the final model. Random Forest is a provisional demonstration candidate only.
- C19 and C20 stay unsupported, and must not be presented as established results.
- The final deadline, team status and AI-assistance policy remain unknown.

## 11. Independent review corrections

| # | Correction | Where it is done |
|---:|---|---|
| 1 | Gate coverage stated exactly | Section 2, `docs/scoring_semantics.md`, v2 tables, claims C1 and C2 |
| 2 | Tolerance kept at 1e-12, with dtype, basis and observed maximum | `docs/scoring_semantics.md` section 8. Scores are not rounded |
| 3 | False-positive measures separated, Friday results preserved | Section 4, v2 tables, claim C8, README |
| 4 | Portscan rule kept, and described as a conservative label | Section 5, v2 tables, claim C12 |
| 5 | Lookalike scope corrected | Section 4, v2 tables. A wording check now fails any living-document line quoting 1,129 without "week" |
| 6 | ICMP and reverse-flow issues added to M6, with labels preserved | Section 9 |
| 7 | Multi-seed stability in M6, on training and validation data only | Section 9 |
| 8 | C1 to C20 audited individually | `docs/claims_register.md` |
| 9 | M6 scope revised | Section 9, `docs/ROADMAP.md` |
| 10 | Git review | `.gitattributes`, `CLAUDE.md` sections 4 and 11. Findings are in the correction report |
| 11 | Final gate | Results are in the correction report |

The audit also found errors in this project's own review documents, now fixed: claim C8 said the
target was missed on mean for both models, which is false for HistGradientBoosting on
`friday_holdout` (0.983%), and claim C9 said "most" ICMP flows, which is false at seed 43 (44%).
