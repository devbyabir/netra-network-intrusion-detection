# Claims Register

This file lists what the project may claim from its evidence so far. Results come from one 2017
testbed, and they do not show real-world effectiveness. Reports and slides should use only these
claims, with their limits.

Each claim was audited on its own against its evidence, on 2026-11-05.

- **Supported:** the evidence shows the claim as worded, within the stated scope.
- **Qualified:** the evidence shows only part of it, or it is a judgement or decision. The limit must
  be stated whenever the claim is used.
- **Unsupported:** no evidence exists. Do not make the claim.

Unless stated, numbers use the CNS 2022 improved CIC-IDS-2017 release, the primary policy, the 1%
provisional target, and seeds 42, 43 and 44.

## Audit

| ID | Claim | Status | Supporting evidence | Evidence location | Scope and limitations |
|---|---|---|---|---|---|
| C1 | All 276 binary jobs reproduced identically across two full scoring v2 runs | Supported | 276 of 276 hash records match, at all threads and at 4 threads | `results/m5_v2/reproducibility.json` | Binary jobs only. The 11 multiclass jobs were not rescored. One machine, one OS, pinned libraries |
| C2 | The second gate passed on 33 jobs, including all 23 Logistic Regression jobs | Supported | Each job gave 1 distinct score array in 15 runs, and row order and batch size changed nothing | `results/review/gate2_investigation.json`, `docs/scoring_semantics.md` | 33 of 287 jobs. The other 254 had no gate-level test. One shuffle seed. Repeats cannot prove behaviour for every input |
| C3 | Fixed-order Logistic Regression agrees with scikit-learn within the 1e-12 tolerance | Supported | Largest difference: 3.41 × 10^-13 on decision scores, 3.09 × 10^-14 on probabilities, in float64 | `results/review/gate2_investigation.json`, `docs/scoring_semantics.md` | Test rows of 23 jobs. It is a separate method, and its bytes differ from the library. Agreement does not guarantee identical flags |
| C4 | Every count that changed between M5 and v2 is explained by flows tied with the threshold | Supported | 3 of 828 job and point pairs changed, and each M5 count lies between the `>` and `>=` counts at v2's threshold | `results/m5_v2/all_points_comparison.json` | Binary jobs only. Exact-sum proof ran on one job. The BLAS cause for Logistic Regression is inferred, not traced |
| C5 | M4 and M5 evidence has not changed since it was protected | Qualified | 1,913 files verified before and after each review stage | `results/review/evidence_manifest.json` | The manifest was created after M5 finished, so it cannot show the files were unchanged before 2026-11-05 05:36 UTC. M5's package separately covers models, fit records, selections, configs and splits, but not results |
| C6 | On `friday_calibrated`, Random Forest's Dataset-labelled Benign FPR is 1.198% and its combined non-attack alert rate is 2.515% | Supported | Means of 3 seeds, recounted from raw scores for seed 42 | `docs/m5_v2_result_tables.md`, `results/m5_v2/categories/` | Friday is reused development and diagnostic data. Labels were not checked against PCAPs. `friday_holdout` differs: 1.185% and 1.795% |
| C7 | Attempted/Ambiguous flows are a large share of non-attack alerts on Friday | Qualified | Random Forest, `friday_calibrated`: 51% to 58% by seed, from 1.4% of non-attack flows | `results/m5_v2/categories/` | Varies widely: 29% to 41% for Random Forest on `friday_holdout`, 17% to 56% for HistGradientBoosting on `friday_calibrated`, and 0% to 49% on `friday_holdout` |
| C8 | The 1% provisional target was not consistently achieved on Friday | Qualified | Dataset-labelled Benign FPR met it on 1 of 3 Random Forest seeds on each Friday split. HistGradientBoosting met it on 1 of 3 and 2 of 3. No TCP-specific rate met it | `docs/m5_v2_result_tables.md` | **Reworded in this audit.** The earlier text said the target was missed on mean for both models, which was wrong: HistGradientBoosting's `friday_holdout` mean is 0.983%. The result depends on the measure, the split and the seed, and the target is provisional. Logistic Regression reaches it on `friday_calibrated` with recall of only 0.1291 |
| C9 | On Friday, false positives concentrate in TCP, and Random Forest flags many benign ICMP flows | Qualified | TCP-specific FPR 2.889% against 0.248% for UDP. ICMP: 129, 67 and 139 of 151 flagged by seed | `docs/m5_v2_result_tables.md`, `results/m5_v2/categories/` | **Reworded in this audit:** "most" did not hold at seed 43 (44%). `friday_calibrated` only. 151 ICMP flows. The cause is unknown and is in M6 scope |
| C10 | Friday FPR does not separate Random Forest from HistGradientBoosting | Qualified | Seed ranges overlap on both Friday splits: 0.991% to 1.303% against 0.905% to 1.152%, and 0.856% to 1.411% against 0.924% to 1.097% | `docs/m5_v2_result_tables.md` | FPR only, with 3 seeds and no significance test. Recall does separate them on `friday_holdout`: 0.9963 against 0.6711 |
| C11 | Random Forest's Portscan results are timing-dependent experimental evidence | Qualified | On `friday_holdout`, recall falls from 0.9984 to 0.0021 without timing features | `docs/milestones/M05-corrections-sensitivity.md`, `docs/m5_v2_result_tables.md` | One dataset and one attack tool. It is not evidence of general-purpose scan detection |
| C12 | Budget-violating or low-score Portscan operating points are experimental, not operationally acceptable | Qualified | All 150 rows at 1% and 133 of 150 at 0.1% meet the rule | `docs/m5_v2_result_tables.md` | Project reporting rule, kept for reproducibility. It is a conservative label and not a reliable ranking mechanism. Passing it proves nothing about detection |
| C13 | Random Forest's Portscan recall on `friday_holdout` is sensitive to the threshold | Qualified | Recall falls from 0.9984 to 0.1941 at ten times the threshold, on 3 of 3 seeds | `docs/m5_v2_result_tables.md` | That split only. On `friday_calibrated` recall holds at 0.9944 |
| C14 | Random Forest is a provisional demonstration candidate, not a final selection | Qualified | Recorded review decision | `docs/milestones/M05-review-response.md` | A decision, not a measured result. Selection flips across seeds, and C10 shows no clear FPR advantage |
| C15 | The 1% figure is a provisional project target | Supported | No instructor or proposal source for it exists in this workspace | `docs/milestones/M05-review-response.md` | Holds until the instructor's guideline and the approved proposal are checked |
| C16 | The saturated late-Thursday window inflated validation scores, and did not drive seed 42 choices | Qualified | Held-out PR-AUC falls from 1.0000 to 0.9544 (RF) and 0.9996 to 0.4112 (HGB). All five rules agree at seed 42 | `docs/selection_sensitivity.md`, `results/selection_sensitivity/results.json` | Seed 42 only. Random Forest's choice flips at seed 43, and HistGradientBoosting's at seed 44 under four of five rules |
| C17 | Recall on held-out attack families varies widely by family and model, from 0.0000 to 1.0000 | Supported | The M5 table shows the full range across 9 held-out families | `docs/milestones/M05-corrections-sensitivity.md` | M5 numbers. Heartbleed (11 flows) and Infiltration (36 flows) are too small to conclude anything |
| C18 | On Portscan timing, ablation is stronger evidence than SHAP | Qualified | SHAP gives timing 18.7% of attribution, yet removing timing takes recall to 0.0021 | `docs/milestones/M05-corrections-sensitivity.md` | A judgement about evidence types, drawn from one model and one dataset. SHAP used a 400-flow sample per group |
| C19 | The system generalizes to other networks | Unsupported | None | None: M8 has no data | Do not claim. M8 is planned as prospective external validation |
| C20 | Performance on unseen data is known | Unsupported | None | None: Friday was reused | Do not claim. Friday cannot answer this |

**Audit outcome:** 7 Supported, 11 Qualified, 2 Unsupported. C8 and C9 were reworded because their
earlier wording went beyond the evidence. C1, C2, C4, C14 and C16 were narrowed or reworded to state
their scope.

## Claims not allowed

Do not write any of the following, in reports, slides or the demo:

- Friday is a final test or blind test. <!-- wording: quoted -->
- Any model shows robust detection of attacks, or of Portscan. <!-- wording: quoted -->
- Random Forest is the approved model or the final selection. <!-- wording: quoted -->
- Flows are confirmed benign or confirmed attacks. No PCAP was inspected. <!-- wording: quoted -->
- All 287 jobs passed the reproducibility gate.
- The 1% target was consistently achieved on Friday.
- The combined non-attack alert rate is a conventional FPR.
- The 1% target is an instructor requirement, until that is verified.
- The Portscan reporting rule ranks models, is a general scientific definition, or proves
  general-purpose scan detection.
- Results show real-world effectiveness, or real-time detection.
- The project detects ARP or DNS spoofing, or has independently validated labels.
- The project holds a licence to redistribute the dataset.
