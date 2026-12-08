# Selection Sensitivity: the Saturated Late-Thursday Window

**Status:** complete. M5's selection records and frozen models are unchanged, and no Friday row was
read. Raw results: `results/selection_sensitivity/results.json`. Friday is development/diagnostic
data, and it was not scored for any variant here.

## 1. Question

M5 chose Friday parameters from the mean PR-AUC of three windows. The third, late Thursday, is
nearly saturated: 17,942 of its 17,979 attacks are `Infiltration - Portscan`, and early Thursday's
training rows contain the same attack run. Would a fairer rule choose differently?

## 2. Variants

All were fixed in `configs/selection_sensitivity.toml` before running.

| Rule | Definition |
|---|---|
| M5 rule | Mean PR-AUC over M5's three windows |
| Drop late Thursday | Mean over the first two windows |
| Held-out late Thursday | Replace the window with one whose training rows have no `Infiltration - Portscan` (47,864 flows removed) |
| Per-family mean | Mean PR-AUC of each attack label against benign flows, with at least 100 validation flows |
| Rank aggregation | Mean rank across windows, using the held-out window |

Each ran on seeds 42, 43 and 44. Logistic Regression ran once.

## 3. Results

**Reproduction:** at seed 42, every M5 window score repeated exactly, for all four models.

Does each rule agree with M5's frozen choice?

| Model | M5 choice | Seed | M5 rule | Drop | Held-out | Per-family | Rank |
|---|---|---:|---|---|---|---|---|
| Random Forest | depth 20 | 42 | Yes | Yes | Yes | Yes | Yes |
| | | 43 | **No** | **No** | **No** | **No** | **No** |
| | | 44 | Yes | Yes | Yes | Yes | Yes |
| HistGradientBoosting | 200 iterations | 42 | Yes | Yes | Yes | Yes | Yes |
| | | 43 | Yes | Yes | Yes | Yes | Yes |
| | | 44 | **No** | **No** | **No** | **No** | Yes |
| Logistic Regression | C = 1.0 | 42 | Yes | Yes | Yes | Yes | Yes |
| Isolation Forest | 4,096 samples | 42 | Yes | Yes | Yes | Yes | Yes |
| | | 43 | Yes | Yes | Yes | Yes | Yes |
| | | 44 | Yes | Yes | Yes | Yes | Yes |

Seed 42 late-Thursday PR-AUC, before and after holding the scans out of training:

| Model and setting | Original window | Held-out window |
|---|---:|---:|
| Random Forest, depth 12 | 1.0000 | 0.7480 |
| Random Forest, depth 20 | 1.0000 | 0.9544 |
| HistGradientBoosting, 100 iterations | 0.9998 | 0.2030 |
| HistGradientBoosting, 200 iterations | 0.9996 | 0.4112 |
| Logistic Regression, C = 0.01 | 0.8439 | 0.1602 |
| Logistic Regression, C = 1.0 | 0.9329 | 0.1695 |
| Isolation Forest, 256 samples | 0.3483 | 0.3483 |
| Isolation Forest, 4,096 samples | 0.3975 | 0.3975 |

Isolation Forest is unchanged because it trains on benign flows only.

## 4. Findings

- **The saturated window did not drive M5's choices.** At seed 42, all five rules agree with M5.
- **The window did inflate apparent quality.** Without same-run scans in training, its scores fall
  sharply for the supervised models.
- **Seed matters more than the rule.** Random Forest's choice flips at seed 43 under all rules, and
  HistGradientBoosting's at seed 44 under four of five. M5 selected on seed 42 only, so its choices
  are less stable than its report's window agreement suggests.
- **Per-family averaging adds little here.** In the held-out window only `Infiltration - Portscan`
  reaches 100 flows, so that window's mean rests on one family.

## 5. Decision boundary

Under the study protocol, a changed choice is reported and goes no further. No alternative parameters
were scored on Friday, and M5 is not changed. Whether to use multi-seed selection in later work is
to resolve model selection.
