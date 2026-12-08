# Preprocessing and Experimental Design

**Status:** implemented in Milestone 3, and conditionally approved in the Milestone 3 review.
Numbers come from run `20261104T165700Z`, shown in full in [split_tables.md](split_tables.md).
Model results are in [m4_result_tables.md](m4_result_tables.md).

## 1. Approved decisions

| Topic | Decision |
|---|---|
| Dataset | CNS 2022 improved CIC-IDS-2017 release |
| Attempted flows, primary | Relabelled benign, as the dataset authors recommend. Never a class |
| Attempted flows, sensitivity | Excluded; and category-specific treatment |
| Protocol 0 | Excluded from the primary model with documented reasons; included in a sensitivity run |
| `Infiltration - Portscan` | Original label always kept as its own class; in the Portscan family for family-level experiments |
| `Protocol` | Kept in the initial features, with ablation and TCP/UDP evaluation |
| Friday | Development and diagnostic evaluation, reclassified after the M5 review. Never used for selection |
| Time-blocked split | Secondary estimate |
| Rare classes | Kept for binary. 30 flows is an exploratory minimum for multiclass, and fewer than 100 evaluation flows is flagged low-confidence |
| Reverse-direction flows | The 644 flows keep their labels, are flagged, and are left out in a sensitivity analysis |
| Portscan limitation | Primary model stays flow-based. Source-level aggregation is a possible future extension only |
| Gap | 120 s stays the main split. 300 s is the preferred sensitivity value, and 600 s is documented only |
| Duplicates | Report both all-flow and unseen-pattern evaluation |

## 2. Populations

| Scenario | Rows | Benign target | Attack target | Set aside |
|---|---:|---:|---:|---|
| **primary** | 2,098,466 | 1,593,037 | 505,429 | 1,510 Protocol 0 |
| attempted_excluded | 2,086,487 | 1,581,058 | 505,429 | 1,510 Protocol 0, 11,979 Attempted |
| attempted_category_specific | 2,098,466 | 1,586,166 | 512,300 | 1,510 Protocol 0 |
| protocol_zero_included | 2,099,976 | 1,594,545 | 505,431 | None |

**Attempted mapping.** Primary sends all 11,979 flows to benign. The category-specific scenario
counts categories 1 and 6 (6,871 flows) as attacks and the rest (5,108) as benign:

- Category 1, Port/System closed: hosts still trying to reach their controller, which is
  evidence of infection.
- Category 6, Target System Unresponsive: attack traffic the overloaded target could not answer.

Those 6,871 flows stay out of multiclass, and no scenario creates an Attempted class.
`original_label` always holds the dataset's own label.

**Sensitivity comparisons in M5 vary training labels,** and results are also reported on a common
population without Attempted flows, so scenarios can be compared.

## 3. Value cleaning

These rules look at one row at a time and learn nothing, so they are safe before splitting.

| Problem | Rows | Treatment |
|---|---:|---|
| Infinite `Flow Bytes/s` and `Flow Packets/s` | 5 each | To missing |
| Impossible `Fwd Header Length` | 461 | To missing |
| Impossible `Bwd Header Length` | 657 | To missing |

Rows are kept, because several are rare attacks. Missing values are filled by the pipeline,
using medians learned from training rows only.

## 4. Feature policy

Feature sets are fixed lists, chosen before any model exists, using no labels from Friday or
any test set.

| Set | Features | Removes (beyond 6 identifiers and 2 target columns) |
|---|---:|---|
| `reference` | 83 | Nothing |
| **`primary`** | 77 | `Dst Port`, `ICMP Code`, `ICMP Type`, `Fwd Segment Size Avg`, `Bwd Segment Size Avg`, `Average Packet Size` |
| `primary_no_protocol` | 76 | As primary, plus `Protocol` |
| `strict` | 74 | As primary, plus `FWD Init Win Bytes`, `Bwd Init Win Bytes`, `Fwd Seg Size Min` |

**Protocol ablation (M5):** compare `primary` with `primary_no_protocol`, each evaluated on all,
TCP and UDP flows. If removing `Protocol` changes UDP results sharply, the model was using a
protocol shortcut. The 237 UDP attack flows are too few for a strong conclusion.

## 5. Tasks

| Task | Target | Allowed splits |
|---|---|---|
| Binary detection | `binary_target` | All |
| Multiclass classification | `analysis_label` | Time-blocked only |

Code enforces this: asking a binary-only split for multiclass raises an error.

**Multiclass scope** (`time_blocked_gap120`): 11 classes scored, using a 30-flow exploratory
minimum. No scored class has fewer than 100 test flows.

| Excluded from multiclass | Train | Validation | Test |
|---|---:|---:|---:|
| Heartbleed | 6 | 2 | 3 |
| Infiltration | 21 | 7 | 8 |
| Web Attack - Brute Force | 41 | 13 | 13 |
| Web Attack - SQL Injection | 13 | 0 | 0 |
| Web Attack - XSS | 10 | 3 | 3 |

These classes stay in binary detection. **No class-specific success may be claimed for them.**

## 6. Splits

| Split | Tasks | Purpose | Status |
|---|---|---|---|
| `random` | Binary | Shows how much a random split overstates results | Reference only |
| `friday_holdout` | Binary | Detection on a later day | Primary temporal test |
| `time_blocked_gap{0,120,300,600}` | Binary, multiclass | Known classes, later in time | Secondary |
| `leave_out_<family>` (8) | Binary | Attack families absent from training | Generalization test |
| `leave_out_dos_and_ddos` | Binary | Stricter test, because of their shared response size | Required |

### Friday holdout

| Role | Days | Rows | Attack rows |
|---|---|---:|---:|
| Train | Monday to Wednesday | 1,189,409 | 178,578 |
| Validation | Thursday | 361,795 | 71,907 |
| Refit train | Monday to Thursday | 1,551,204 | 250,485 |
| Test | Friday | 547,262 | 254,944 |

- Preprocessing is fitted on training rows only.
- Feature sets are fixed, so Friday labels cannot influence them.
- Thresholds and hyperparameters use train and validation only.
- Refitting on Monday to Thursday is allowed once, after settings are fixed.
- Code rejects a split with any Friday row in train, validation or refit.

**Binary only.** Friday's `Portscan` label never occurs earlier (its family does, through
Thursday), and DDoS and Botnet have no training examples.

### Time-blocked

Each original label, and benign traffic within each day, is sorted by timestamp and cut into
blocks in order, with a gap between them. Fast attacks can place thousands of flows inside
one gap, so all blocks shrink together until the test block keeps its share.

**Gap validation (measured)**

| Gap | Purged rows | Scored classes | Test attack rows | Test attack rows with a training pattern | Classes sharing a run with train | Confirmed attacks not split |
|---|---:|---:|---:|---:|---|---|
| 0 s | 0 | 11 | 101,100 | 87.25% | 15 of 15 | None |
| **120 s (main)** | 142,315 | 11 | 83,048 | 83.85% | 14 of 14 | Web Attack - SQL Injection |
| 300 s | 309,902 | 10 | 49,725 | 83.80% | 13 of 13 | DoS GoldenEye, Web Attack - SQL Injection |
| 600 s | 234,385 | 6 | 18,593 | 98.12% | 7 of 7 | 8 classes, including DDoS and DoS Hulk |

- 120 seconds stays the main value, because flows last up to 120 seconds.
- **300 seconds did not fully pass validation:** `DoS GoldenEye` can no longer be split, and test
  attack rows fall by 40%. It is the preferred sensitivity value over 600 seconds, not a
  replacement for 120 seconds.
- **600 seconds is not comparable.** It exceeds many attack durations, so most classes stay in
  training. It is kept as a documented sensitivity run only.
- **No gap removes run overlap:** every class in every test block shares an attack run with
  training.
- Under 120 seconds, `Web Attack - SQL Injection` stays in training only, so this split cannot
  test it. `DoS GoldenEye` has a larger test block than training block, because the attack lasts
  only 10 minutes.
- Boundaries, counts and removed flows per group are saved in the split summary, and shown in
  [split_tables.md](split_tables.md).

**Limitations:**

- Chronological within a group, not across the week.
- 11 of 15 attack classes have one run, so the test block continues the same attack
  execution. It estimates later performance within a run, not on a new campaign.
- 83.85% of test attack rows repeat a training pattern even at the default gap.

### Leave one family out

Every flow of a held-out family leaves training and validation, including Attempted flows,
which would otherwise teach that this traffic is benign. The test set is all confirmed flows
of the family plus the benign test block.

| Family | Test attack flows | Reporting |
|---|---:|---|
| Portscan | 230,831 | Recall with interval |
| DoS | 171,634 | Recall with interval |
| DDoS | 95,144 | Recall with interval |
| Brute Force | 6,933 | Recall with interval |
| Botnet | 736 | Recall with interval |
| Web Attack | 104 | Recall with interval, flagged small |
| Infiltration | 36 | Counts only |
| Heartbleed | 11 | Counts only |
| DoS and DDoS jointly | 266,778 | Recall with interval |

**No multiclass claim is made here.** A model cannot name a family it never saw.

## 7. Duplicates and group leakage

**Unseen-pattern policy (exact):**

1. A pattern is a 64-bit hash of a row's 47 non-timing `primary` features.
2. A test row is "unseen" if its pattern never occurs in the rows the model trains on. For the
   Friday holdout, that means `refit_train`.
3. Only the test set is filtered. Training is never changed.
4. All-flow and unseen-pattern results are always reported together.

| Split | Test attack rows | Unseen-pattern attack rows |
|---|---:|---:|
| `random` | 101,086 | 11,777 |
| `friday_holdout` | 254,944 | 96,652 |
| `time_blocked_gap120` | 83,048 | 13,410 |

**Friday's unseen attacks are nearly all DDoS:** DDoS 95,144, Botnet 736, Portscan only 772.

**Remaining leakage that filtering does not remove:**

| Link | Measured on `friday_holdout` | On `time_blocked_gap120` |
|---|---:|---:|
| Test attack rows from a source seen in training attacks | 254,325 | 83,048 |
| Test attack rows sharing a Flow ID with training | 29,040 | 42,617 |

- **Near-duplicates:** patterns differing by one byte count as new, so unseen-pattern scores can
  still be optimistic.
- **Same run:** see the time-blocked limitations.
- **Same testbed:** every split comes from one network and one week.
- Excluding exact matches therefore does **not** eliminate leakage.

## 8. Critical finding: scans look benign without ports and timing

**Measured:** share of attack flows whose non-timing pattern also occurs as a true benign flow.

| Label | With `Dst Port` (`reference`) | Without (`primary`) |
|---|---:|---:|
| Portscan | 0.43% | **99.52%** |
| Infiltration - Portscan | 0.10% | **20.74%** |
| All other classes | 0.11% or less | 0.11% or less |

Attempted relabelling is not the cause. No Portscan match depends only on Attempted flows, and
across all attack classes just 1 flow does (in `DoS Slowhttptest`).

**Interpretation:** a scan is a many-ports pattern across flows, while one flow of it looks
like one refused connection.

**Correction after Milestone 4.** The percentages above are accurate but gave the wrong
impression. Portscan flows match benign patterns, but those patterns are rare in benign traffic:
the two patterns holding 157,795 scans match only 1,129 true benign flows across the whole week.
Scans are not typical of benign traffic. A flow with these values is simply not unique to scans.
See [M04-baselines.md](milestones/M04-baselines.md).

**Future extension, not in the primary architecture:** source-level aggregation, such as distinct
destination ports per source in a time window, would describe the behaviour that defines a scan.
It would need its own leakage review and owner approval.

## 9. Claims this design supports

| Supported, if results allow | Not supported |
|---|---|
| Detection on this dataset under stated splits | Real-world detection rates |
| Flagging families absent from training | Naming an unseen family |
| Effects of splits and shortcuts on scores | Stealth, UDP or firewalled scan detection |
| | ARP or DNS spoofing detection |
| | Class-specific results for the five rare classes |
| | Failed connection attempts, or single-packet flows |
| | Independent validation of labels |

## 10. Reproduce

```bash
.venv/Scripts/python -I -m nids.data.acquire
```
```bash
.venv/Scripts/python -I -m nids.data.prepare
```

The second command rebuilds every split, stops if a hard check fails, and writes
`data/processed/split_assignments.parquet`, `results/splits/` and `docs/split_tables.md`.
