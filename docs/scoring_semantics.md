# Scoring Semantics and Threshold Ties

**Status:** the first verification test failed on Logistic Regression. The study adopted a fixed-order scoring
method for that model, and a stricter second verification test then passed on all 33 jobs. Raw results:
`results/review/tie_investigation.json` (first verification test, unchanged), `results/review/linear_candidate.json`
and `results/review/gate2_investigation.json`. M5 results are unchanged.

## 1. The problem

M5 found that scoring one frozen Random Forest twice could give different false-positive counts.
scikit-learn adds each tree's output as its thread finishes, and floating-point addition depends on
order. Scores then differ in the last bit, and a flow tied with a threshold can change side.

## 2. Rules

- **Scores are never rounded.** Rounding would hide ties. The `1e-12` width in M5's audit measures
  ties, and it never reaches scoring.
- **Flagged means `score > threshold`: strictly greater, never `>=`.** A flow tied with the threshold
  is not flagged, so the calibration budget holds. Tied flows are reported beside results, not hidden.
- **Thresholds and scores use the same method.** M5's thresholds came from thread-ordered scores, so
  deterministic scoring needs recomputed thresholds, saved as a separate version.
- **Row order must not matter.** A flow's score cannot depend on its position or batch.

## 3. First verification test

This section records the first verification test as it ran. It failed, and the record stays unchanged.
These runs show behaviour on this machine with these library versions, and nothing wider.
Each of 12 jobs ran 5 repeats at 1, 4 and all threads, in separate processes, giving 15 runs of the
chosen method per job. Each process set its thread limits before numerical libraries loaded.

| Model type | Jobs | Method tested | Identical across 15 runs | Row order and batches |
|---|---:|---|---|---|
| Random Forest | 5 | Fixed tree order | **Yes** | Pass (one job tested) |
| HistGradientBoosting | 2 | Library | **Yes** | Pass (one job tested) |
| Isolation Forest | 1 | One thread | **Yes** | Pass |
| Single feature | 1 | Library | **Yes** | Pass |
| Majority class | 1 | Library | **Yes** | Pass |
| Logistic Regression | 2 | Library | **No** | **Fail** (one job tested) |

**Random Forest as saved** (all threads) gave 5 different score arrays in 5 repeats, on all 5 jobs.
Thresholds varied on 2 jobs. In this run, `leave_out_dos_and_ddos`, seed 43 gave both 2,438 and 2,618
false positives. Fixed tree order equals scikit-learn's own single-thread scores byte for byte, on
all 5 jobs.

**Logistic Regression** gave one score array per thread setting: 3 distinct arrays across 15 runs.
Its thresholds and false-positive counts did not change on these 2 jobs. Only the bytes differed.
*Inferred:* the cause is the matrix product, whose summation order depends on threads and block
shape. It was not traced inside the BLAS library.

## 4. True ties and rounding near-ties

For the largest known case (`time_blocked_gap120`, Random Forest, `no_timing`, seed 43), exact
summation with `math.fsum` shows a true tie, not a rounding effect:

| Measure | Value |
|---|---:|
| Flows within 1e-12 of the threshold | 1,167 |
| Flows exactly on the threshold, fixed tree order | 1,167 |
| Distinct fixed-order scores | 1 |
| Distinct exact sums | 1 |
| Distinct leaf paths | 2 |

Only this job was checked this way. Other jobs may hold rounding near-ties.

## 5. Effect of the comparison rule

False positives under fixed tree order or the deterministic method, with recomputed thresholds:

| Job | `>` | `>=` | M5 saved |
|---|---:|---:|---:|
| `no_timing`, time-blocked, RF, seed 43 | 2,270 | 3,437 | 2,270 |
| `primary_no_protocol`, `friday_holdout`, RF, seed 42 | 5,237 | 8,108 | 5,237 |
| `leave_out_dos_and_ddos`, RF, seed 43 | 2,438 | 2,618 | 2,618 |
| Core `friday_holdout`, RF, seed 43 | 5,743 | 5,923 | 5,743 |
| Core `random`, HGB, seed 42 | 2,633 | 3,203 | 2,633 |
| Core `friday_calibrated`, single feature | 2,376 | 22,368 | 2,376 |
| Core `friday_calibrated`, majority class | 0 | 292,318 | 0 |

The last rows show why the rule must be explicit. Under `>=`, a constant model flags every flow.

## 6. Logistic Regression method

The method is named `fixed_order_linear` in every result. It starts from the intercept and adds
feature terms one at a time, in column order. The candidate test below came first, and the study team
then adopted the method. It replaces no M5 result: M5 stays as saved, and v2 is a separate version.

| Job | Runs | Identical | Row order and batches | Largest difference from library | FP |
|---|---:|---|---|---:|---:|
| Core `friday_calibrated` | 15 | Yes | Pass | 2.7 × 10^-14 | 19 |
| `leave_out_dos_and_ddos` | 15 | Yes | Pass | 6.2 × 10^-15 | 2,022 |

## 7. Second verification test

The second verification test ran from scratch in `nids.review.gate`, with tolerances fixed in
`configs/scoring_review.toml` before it ran. It covered all 23 Logistic Regression jobs, including
the one multiclass job, and the other 10 jobs from the first verification test. Each job ran 5 repeats at 1, 4 and
all threads, giving 15 runs. Row order and batch checks ran on **all 33 jobs at every thread setting**:
one seeded shuffle, and batches of 1,000 and 65,536 rows.

| Model type | Method | Jobs | Distinct score arrays per job | Row order and batches |
|---|---|---:|---:|---|
| Logistic Regression, binary | `fixed_order_linear` | 22 | 1 | Pass |
| Logistic Regression, multiclass | `fixed_order_linear` | 1 | 1 | Pass |
| Random Forest | `fixed_order_forest` | 5 | 1 | Pass |
| HistGradientBoosting | `library` | 2 | 1 | Pass |
| Isolation Forest | `library_single_thread` | 1 | 1 | Pass |
| Single feature | `library` | 1 | 1 | Pass |
| Majority class | `library` | 1 | 1 | Pass |

Thresholds and false-positive counts were also identical across the 15 runs of each binary job. On
all 5 Random Forest jobs, fixed tree order equalled scikit-learn's single-thread scores byte for byte.
scikit-learn's own Logistic Regression scoring still gave 2 or 3 distinct arrays on each of the 22
binary jobs, so the fixed-order method is needed.

**Structure, on all 23 Logistic Regression jobs.** Each of these held at every thread setting:

- Transformed columns, the names seen at fit and the pipeline's output names are the same list. The
  count is 79 for `primary` (`Protocol` becomes `is_tcp`, `is_udp` and `is_icmp`) and 76 for
  `primary_no_protocol`.
- There is one coefficient per feature, one coefficient row for binary and one per class for
  multiclass.
- The intercept is applied once: an all-zero row returns exactly the intercept.
- Inputs, coefficients, intercepts and scores are float64. The attack class is the positive class.

**Agreement with scikit-learn, on test rows.**

| Measure | Tolerance, fixed in advance | Largest observed |
|---|---:|---:|
| Decision score | 1e-12 × max(1, \|library score\|) | 3.4 × 10^-13, at scores up to about 401 |
| Attack probability | 1e-12, absolute | 3.1 × 10^-14 |
| Multiclass labels differing from the library | 0 | 0 |

Passing this comparison shows the method computes the same quantity. It does not show that flagged
sets match M5, because a very small difference can still move a flow across a threshold. The v2
comparison with M5 measures that directly.

## 8. Numerical tolerance

The tolerance stays at 1e-12. It tests whether `fixed_order_linear` computes the same quantity as
scikit-learn. It never changes a score, a threshold or a flag.

| Item | Decision scores | Attack probabilities |
|---|---|---|
| Floating-point type | float64 | float64 |
| Compared with | `decision_function` | `predict_proba`, attack column |
| Rows | Test rows of each job | Test rows of each binary job |
| Rule | \|ours − library\| ≤ 1e-12 × max(1, \|library\|) | \|ours − library\| ≤ 1e-12 |
| Largest observed difference | 3.41 × 10^-13 | 3.09 × 10^-14 |
| Jobs | 23 | 22 |

The largest decision score was about 401. The largest difference is below 1e-12 even before scaling,
so every row passes without relying on the relative term. The multiclass job's largest difference was
1.28 × 10^-13. Calibration rows were not compared with the library, though they use the same method.

Scores are never rounded, in this comparison or anywhere else, so ties stay visible.

## 9. Coverage

| Check | Jobs covered |
|---|---|
| Second verification test: threads, repeats, row order, batches | 33 of 287, including all 23 Logistic Regression jobs |
| Two full v2 runs compared by hash | All 276 binary jobs |
| Rescored in v2 | 276 binary jobs. The 11 multiclass jobs were not rescored |

## 10. Limits

- Results cover one machine, one operating system and these pinned library versions.
- Repeat counts show repeatability in these runs. They cannot prove it for every input.
- The two full v2 runs compare hashes at only two thread settings, without row-order or batch tests.
  Those tests ran on the 33 verification jobs alone.
- The shuffle check used one seed.
- `feature_set_columns` in the verification record always reads 0. It is an unused placeholder and no check
  depends on it. The column counts above come from `feature_columns_counted`.
