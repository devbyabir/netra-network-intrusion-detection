# Dataset Audit Report: Improved CIC-IDS-2017

**Audit run:** `20261104T154441Z`, saved in `results/audit/`. Full tables are in
[dataset_audit_tables.md](dataset_audit_tables.md), generated from that run.
**Dataset SHA-256:** `97fdb91d339e2d8cf5627f981b831e5e7e400b981c58181c451a38fd03c48883`
**Scope:** description only. No model was trained and no data was changed.

Evidence labels used below: **Measured** comes from the audit run. **Derived** is
arithmetic on measured values. **Documented** comes from the dataset authors or a cited
paper. **Hypothesis** is my interpretation and has not been verified.

## 1. Summary

The dataset is structurally clean: all rows loaded, the schema is consistent, and there
are almost no missing values. **Its risks are in what the data represents, not in file
quality.**

| # | Finding | Severity | Consequence |
|---|---|---|---|
| 1 | 77.15% of rows repeat another row once timing is ignored | **High** | Random splits are invalid; class sizes overstate real diversity |
| 2 | Attack classes are tied to fixed hosts and ports | **High** | Identifiers must be excluded; `Dst Port` is a testbed shortcut |
| 3 | Most classes can be picked out by one exact value | **High** | High scores may reflect the testbed, not attack behaviour |
| 4 | 99.98% of UDP flows are benign, and DNS is 60.5% of benign traffic | **High** | Overall false-positive rates will look better than they are |
| 5 | DDoS and DoS Hulk share one response size | **High** | A held-out DDoS is not truly unseen when Hulk is in training |
| 6 | Excluding Attempted flows reshapes several classes | **Medium** | Removes 97.3% of XSS and 84.7% of Botnet; needs sensitivity analysis |
| 7 | Five classes are too small for per-class scores | **Medium** | They cannot be scored as classes; report counts only |
| 8 | 11 of 15 attack classes have a single run | **Medium** | Time-blocked tests measure continuation of a run, not a new attack |
| 9 | Friday `Portscan` has no labelling section on the authors' page | **Medium** | 159,066 flows rest on labels not yet independently checked |
| 10 | 1,510 Protocol 0 records look like parsing artefacts | **Low** | Proposed for exclusion |

## 2. File structure and integrity

**Measured:** five CSV files, 2,099,976 rows, 91 columns, identical schema across days.
Row counts match an independent line count, so no rows were silently lost. Column types
are 61 integer, 25 float and 5 text. All data fits in memory at 1.71 GiB.

**Integrity:** archive size, SHA-256 and all five CRC-32 values passed. A separate tool
(`sha256sum`) produced the same hash. Rerunning the audit gave identical results, apart
from load time.

## 3. Labels and class imbalance

| Group | Flows | Share of all flows |
|---|---:|---:|
| Benign | 1,582,566 | 75.36% |
| Confirmed attack | 505,431 | 24.07% |
| Attempted | 11,979 | 0.57% |

The largest-to-smallest class ratio is 143,870 to 1 (Benign against Heartbleed). The
24.21% attack share of the primary set is far higher than I would expect in normal
operation, so precision measured here will not carry over to real traffic.

Per-class counts are in the generated tables. All attack labels mapped to a family.

## 4. Attempted flows

**Measured:** the `Attempted` label suffix and `Attempted Category` agree on all rows,
with no unknown category codes.

| Category (documented meaning) | Flows |
|---|---:|
| 0: No payload sent by attacker | 4,845 |
| 1: Port/System closed | 4,067 |
| 2: Attack Startup/Teardown Artefact | 23 |
| 3: No malicious payload | 27 |
| 4: Attack Artefact | 75 |
| 5: Attack Implemented Incorrectly | 138 |
| 6: Target System Unresponsive | 2,804 |

**The exclusion is not neutral.** It removes most of some classes:

| Attack | Confirmed | Attempted | Excluded |
|---|---:|---:|---:|
| Web Attack - XSS | 18 | 655 | 97.3% |
| Web Attack - Brute Force | 73 | 1,292 | 94.7% |
| Botnet | 736 | 4,067 | 84.7% |
| DoS Slowhttptest | 1,740 | 3,368 | 65.9% |
| Infiltration | 36 | 45 | 55.6% |
| DoS Slowloris | 3,859 | 1,847 | 32.4% |

**Zero forward bytes.** Attempted category 0 is defined partly by zero forward bytes, so
I tested whether excluding it creates an artificial rule.

| Group | Flows | Zero forward bytes | Share |
|---|---:|---:|---:|
| Benign | 1,582,566 | 64,897 | 4.10% |
| Confirmed attack | 505,431 | 229,766 | 45.46% |
| Attempted | 11,979 | 11,728 | 97.90% |

All 229,766 confirmed attacks with zero forward bytes are port scans (Portscan 158,925,
Infiltration - Portscan 70,841). **No other confirmed attack class has a single such
flow.** So my concern holds for non-scan attacks, but not for attacks overall.
Consequence: in the primary set, a non-scan attack always has forward payload, and models
cannot learn failed connection attempts. This limits what the primary experiment can claim.

## 5. Missing, infinite and invalid values

| Check | Result (measured) | Explanation |
|---|---|---|
| NaN values | 0 | |
| Infinite values | 5 rows, all benign | All five have zero duration, so rates are undefined |
| Invalid IP addresses | 0 | |
| Ports out of range | 0 | |
| Unparsable timestamps | 0 | |
| Timestamps outside the file's day | 0 | |
| Zero-packet flows | 0 | |
| Exact record duplicates | 0 | |
| Duplicate `id` within a day | 0 | IDs restart each day, so `id` is not globally unique |
| Rows out of time order | 39.6% to 47.3% per day | Files are not chronological, so splits must sort by timestamp |
| `ICMP Code`, `ICMP Type` = -1 | 2,099,373 rows | Exactly the non-ICMP rows, so -1 means "not applicable" (derived) |
| Negative `Fwd/Bwd Header Length` | 593 rows | See below |
| Protocol 0 | 1,510 rows | See below |

**Negative header lengths (593 rows).** Benign 585, Infiltration 5, Heartbleed 3.
*Hypothesis:* integer overflow in very long flows, since the authors describe Heartbleed
as having a very long TCP duration. Negative lengths are impossible, so these values
should be treated as missing. The rows should stay, because 3 of them are among only 11
Heartbleed flows.

**Protocol 0 (1,510 rows).** Benign 1,508, Portscan 2. All have source and destination
port 0, and 1,184 come from `8.6.0.1`. *Hypothesis:* `8.6.0.1` and `8.0.6.4` resemble the
bytes `08 06 00 01` and `08 00 06 04` at the start of an ARP frame, suggesting ARP frames
were misread as IP. The raw PCAPs were not inspected, so this is unconfirmed. **This does
not mean the dataset supports ARP spoofing detection.**

## 6. Duplicates

| Measure (measured) | Value |
|---|---:|
| Record duplicates (all columns except `id`) | 0 |
| Feature duplicates (exact, identifiers ignored) | 263,004 rows (12.52%) |
| Duplicates ignoring timing (53 non-timing features) | 77.15% of rows |
| Feature vectors appearing on more than one day | 52,529 |
| Vectors labelled both benign and attack | 7 (22 rows) |

**Exact matching badly understates repetition.** Ignoring timing shows how few distinct
flows some classes really contain:

| Label | Flows | Unique vectors (no timing) | Extra-copy share |
|---|---:|---:|---:|
| Portscan | 159,066 | 2,029 | 99.4% |
| DDoS | 95,144 | 771 | 99.2% |
| DoS Slowloris | 3,859 | 75 | 98.1% |
| Infiltration - Portscan | 71,767 | 4,068 | 94.3% |
| SSH-Patator | 2,961 | 238 | 92.0% |
| Botnet | 736 | 70 | 90.5% |
| DoS Slowhttptest | 1,740 | 279 | 84.0% |
| FTP-Patator | 3,972 | 1,105 | 72.2% |
| DoS Hulk | 158,468 | 62,875 | 60.3% |
| DoS GoldenEye | 7,567 | 6,295 | 16.8% |

Some repetition is natural, because a tool repeats itself. The problem is that a random
split puts these copies on both sides, and the test then measures recall of memorized
flows. This agrees with Flood et al. (2024), who show near-total train/test overlap under
a standard split of this dataset.

Ignoring timing, 764 attack rows match a benign vector: Portscan 689, Infiltration -
Portscan 73, DoS Slowhttptest 2. These flows cannot be separated without timing.

## 7. Identifier and target leakage

**Target leakage (documented):** `Label` and `Attempted Category` are the answer. Labels
were assigned from source IP, destination IP, port and time window, so those fields can
reproduce the labelling rule directly.

**Identity leakage (measured):** 14 of 15 attack classes come 100% from one source or go
100% to one destination, and 13 use one destination port. The exceptions are the two
port-scan classes for ports, and `Infiltration - Portscan` for hosts.

- Of 441,961 flows from attacker address `172.16.0.1`, only 247 are benign (0.06%, derived).
- `Dst Port` alone reaches 0.788 separation. Botnet is 100% port 8080 and Infiltration
  100% port 444, values that are 0.009% and 0.001% of benign traffic. Those ports are
  testbed choices, not attack behaviour.
- `Timestamp` as a number reaches 0.767, because attacks occur in fixed windows.

`id` scores 0.522, close to no signal, though it is excluded regardless.

**Exact-value shortcuts (measured).** Many classes can be picked out by one exact value
that is almost absent from benign traffic:

| Label | Feature | Value | Class covered | Benign share |
|---|---|---:|---:|---:|
| DoS Hulk | Total Length of Bwd Packet | 11595 | 98.7% | 0.000% |
| DDoS | Total Length of Bwd Packet | 11595 | 95.2% | 0.000% |
| FTP-Patator | Bwd Packet Length Max | 34 | 100.0% | 0.004% |
| SSH-Patator | Fwd Packet Length Max | 640 | 99.8% | 0.011% |
| Infiltration - Portscan | FWD Init Win Bytes | 1024 | 97.7% | 0.002% |
| Web Attack - Brute Force | Fwd Packet Length Max | 602 | 100.0% | 0.013% |

The DoS Hulk value matches the published finding that one default page was targeted
(Flood et al., 2024) and the authors' own note on filtering the attack by byte count.

**Attack families overlap in behaviour.** No full non-timing vector is shared across
families (0.0%), but 156,380 DoS Hulk flows and 90,571 DDoS flows have the identical
response size of 11595. **Holding out DDoS while training on DoS Hulk is therefore not a
clean test of an unseen attack.** Holding both out together is the stricter test.

**Closed-world traffic (measured).**

| Protocol | Benign | Attack |
|---|---:|---:|
| TCP (6) | 581,677 | 505,115 |
| UDP (17) | 998,855 | 237 |
| ICMP (1) | 526 | 77 |
| 0 | 1,508 | 2 |

DNS (port 53) is 957,755 of 1,582,566 benign flows (60.5%). A model can learn "UDP means
benign" and be right almost every time, and 63.1% of benign flows (derived) are UDP. Those
easy flows lower the overall false-positive rate, so **false-positive rates must also be
reported on TCP traffic alone.** The model also has almost no evidence about UDP attacks.

**Redundant features (measured).** No columns are bit-identical, but three pairs have
correlation 1.00000: `Fwd Packet Length Mean` and `Fwd Segment Size Avg`, `Bwd Packet
Length Mean` and `Bwd Segment Size Avg`, `Packet Length Mean` and `Average Packet Size`.
Five more pairs exceed 0.999. Redundancy splits SHAP credit between copies, so it must be
handled before the SHAP audit.

## 8. Related flows and timing

**Measured:** 1,084,507 unique Flow IDs cover 2,099,976 rows. 147,640 Flow IDs appear on
more than one day, and 519 appear with both benign and attack labels. Flow ID is therefore
not a clean grouping key, because ports are reused across unrelated connections.

**Timing:** using a 10-minute gap to separate runs, 11 of 15 attack classes form one run.
Only SSH-Patator (2), Infiltration (2), Portscan (3) and Infiltration - Portscan (3) have
more than one. Every attack label occurs on one day only.

**Friday boundary:** 44,342 of 543,490 Friday primary rows have an exact feature vector
seen earlier (Benign 36,972, Portscan 7,370).

## 9. What each split can evaluate

| Label | Flows | Time-block test flows | Per-class score? | In Friday test | Seen before Friday |
|---|---:|---:|---|---|---|
| DoS Hulk | 158,468 | 31,695 | Yes | No | Yes |
| Portscan | 159,066 | 31,814 | Yes | Yes | Family only |
| DDoS | 95,144 | 19,030 | Yes | Yes | No |
| Infiltration - Portscan | 71,767 | 14,354 | Yes | No | Yes |
| DoS GoldenEye | 7,567 | 1,514 | Yes | No | Yes |
| FTP-Patator | 3,972 | 795 | Yes | No | Yes |
| DoS Slowloris | 3,859 | 773 | Yes | No | Yes |
| SSH-Patator | 2,961 | 593 | Yes | No | Yes |
| DoS Slowhttptest | 1,740 | 348 | Yes | No | Yes |
| Botnet | 736 | 148 | Yes | Yes | No |
| Web Attack - Brute Force | 73 | 16 | **No** | No | Yes |
| Infiltration | 36 | 8 | **No** | No | Yes |
| Web Attack - XSS | 18 | 5 | **No** | No | Yes |
| Web Attack - SQL Injection | 13 | 4 | **No** | No | Yes |
| Heartbleed | 11 | 3 | **No** | No | Yes |

The 30-flow minimum for a per-class score is my assumption, not a standard. Counts assume
a 60/20/20 split.

## 10. Leakage checklist

| Risk | Status | Evidence |
|---|---|---|
| Duplicates across train and test | **Risk confirmed; control designed** | Sections 6 and 8 |
| Same attack run across a split | **Risk confirmed; cannot be fully removed** | 11 of 15 classes have one run |
| Identifiers as shortcuts | **Risk confirmed; control designed** | Section 7 |
| Target columns as features | **Controlled in code and tested** | `schema.py`, `test_audit.py` |
| Preprocessing fit before the split | Not applicable yet | Enforced in Milestone 3 |
| Thresholds tuned on test | Not applicable yet | Enforced in Milestone 5 |

## 11. Limitations of this audit

- **Raw PCAPs were not inspected,** so hypotheses about ARP frames and overflow remain
  unconfirmed.
- **Labels were not independently verified.** The authors' page has no section for
  Friday `Portscan`. Its labelling may be in their code repository, which I did not review.
- **Timing-free duplicates depend on my choice of timing columns,** which uses column
  names. 53 of 83 features were compared.
- **Hash matching** could produce a false match in principle. At 64 bits this is very
  unlikely on this data, but it was not ruled out by direct comparison.
- **Single-feature separation** shows only one-column signal, not combined effects.
- **The audit covers this dataset only.** It says nothing about real-world traffic.

## 12. Addendum after the Milestone 2 review (2026-11-05)

Sections above are preserved as the original audit record. These later findings update them.
Evidence is in [label_review.md](label_review.md).

- **Finding 9 (Friday Portscan):** the official labelling notebook has now been reviewed. The
  published rule reproduces all 159,066 labels. Its limits are documented there.
- **Section 5, negative header lengths:** the cause is the notebook's `int16` cast, not the
  hypothesis given above. Corruption is also wider than negative values: 461 forward and 657
  backward TCP values are impossible.
- **Section 5, Protocol 0:** investigated further. The ARP explanation is better supported, but
  remains unconfirmed, and 326 records are still unexplained.
- **New: no single-packet flows exist** among all 2,099,976 rows.
- **Section 4 and Section 9:** the primary policy changed after review. Attempted flows are now
  relabelled benign in the primary experiment, and exclusion became a sensitivity analysis.
- **Section 9:** multiclass eligibility now comes from the implemented split, not the
  60/20/20 estimate. See [preprocessing_design.md](preprocessing_design.md).
