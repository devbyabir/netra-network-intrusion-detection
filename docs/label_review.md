# Label Review: Friday Portscan, Infiltration - Portscan and Protocol 0

**Saved evidence:** run `20261104T161510Z` in `results/label_review/`, from
`python -m nids.data.label_review`.
**Rule source:** `GintsEngelen/CNS2022_Code`, commit `f0ce502818e5`,
`Labelling/CICIDS2017_labelling_fixed_CICFlowMeter.ipynb`, plus the authors' documentation
pages and the UNB dataset page.

**This is not independent ground-truth validation.** The original PCAP files were not
inspected. This review shows whether labels follow the published rules and what those rules
capture. Evidence labels: **Measured**, **Documented**, **Inferred**, **Unresolved**.

## 1. Conclusion

| Question | Answer |
|---|---|
| Do labels follow the published rule? | **Yes, exactly.** The rule reproduces all 159,066 labels with no mismatches |
| Are they supported for training? | **Yes, with limits:** as dataset labels for SYN, connect and version-style scans |
| What must not be claimed? | Independent validation, or detection of stealth, UDP or firewalled scans |
| Is this label complete? | **No.** 644 related flows are labelled benign, and most scan types are nearly absent |

## 2. Friday Portscan labelling logic

**Documented.** The notebook labels a flow `Portscan` when all of these hold:

| Condition | Value |
|---|---|
| Source IP | `172.16.0.1` |
| Destination IP | `192.168.10.50` |
| Time, round 1 (UTC) | 2017-07-07 16:55:32.117 to 17:19:08.582 |
| Time, round 2 (UTC) | 2017-07-07 17:51:45.450 to 18:24:01.699 |

There is no port, flag, payload or behaviour condition, and no Attempted rule for this class.

**The authors' documentation page has no Friday Portscan section,** so the notebook is the
only source for this rule. The notebook's saved output also shows 159,066 Portscan flows,
matching the released file.

**Measured: rule reproduction**

| Result | Flows |
|---|---:|
| Matching the rule | 159,066 |
| Labelled Portscan | 159,066 |
| Rule match without the label | 0 |
| Label without a rule match | 0 |

## 3. What the label actually contains

**Inferred timezone.** The UNB schedule states no timezone. Adding 3 hours aligns it with
the notebook (13:55 becomes 16:55, 14:51 becomes 17:51), so the schedule below assumes UTC-3.

**Measured: labelled flows per published scan window**

| Published window | Flows | Destination ports | Note |
|---|---:|---:|---|
| Firewall on (round 1) | 344 | 5 | Ports 80, 443, 21, 22, 444 |
| `sS` | 58,444 | 997 | |
| `sT` | 80,207 | 998 | |
| `sF` | 0 | 0 | |
| `sX` | 0 | 0 | |
| `sN` | 2 | 1 | |
| `sP` | 0 | 0 | |
| `sV` | 11,027 | 999 | |
| `sU` | 1 | 1 | |
| `sO` | 24 | 1 | ICMP 23, Protocol 0 1 |
| `sA` | 0 | 0 | |
| `sW` | 2 | 1 | |
| `sR` | 9,015 | 999 | |
| `sL`, `sI`, `b` | 0 | 0 | |

Four windows (`sS`, `sT`, `sV`, `sR`) hold 158,693 of 159,066 flows, or 99.77%. All 159,066
fall inside a published window.

**The label is effectively "SYN, connect and version-style scans".** FIN, Xmas, Null, ACK,
UDP and window scans have between 0 and 2 flows each. Round 1, with the firewall on, has 344
flows, against 158,722 in round 2.

## 4. Ambiguities

### 4.1 Missing single-packet flows

**Documented:** the notebook's `format_csv_for_labelling` calls `df.dropna()`, removing every
row with a missing value. Open pull request
[#3](https://github.com/GintsEngelen/CNS2022_Code/pull/3) by Maxime Lanvin says this removed
valid single-packet flows, and that "almost half of the port scan-related flows" went
unlabelled.

**Measured:** among all 2,099,976 flows, **none has a single packet.** The minimum is 2.

**Inferred:** this supports the pull request's mechanism. Probes that draw no reply would
be single-packet flows, which may explain why firewalled and stealth scans are nearly absent.

**Unresolved:** the size of the loss. The "almost half" figure comes from the pull request, and
I could not verify it without the PCAPs or the tool's output before labelling. Whether this
fully explains the empty windows is also unknown. The pull request is unmerged, and the
discussion on it is unresolved.

**Consequence:** any model here has never seen a single-packet flow. Lab captures in M8 may
contain them, so they will be out of distribution and must be handled and reported explicitly.

### 4.2 Reverse-direction flows are labelled benign

**Measured:** 644 flows from `192.168.10.50` to `172.16.0.1` fall inside the scan windows, all
labelled BENIGN, and 635 have two packets.

**Documented:** the pull request says flow direction can be inverted when packets arrive out
of order. The upstream maintainer said a tool fix addressed the cause, and the pull request's
author disagreed. **Unresolved.**

**Treatment:** labels stay unchanged. These 644 flows are possible label noise, equal to
0.40% of scan-window flows from these two hosts, and M5 must examine them in false-positive
analysis. Note that a model correctly flagging them would be scored as a false positive.

### 4.3 The rule has no behaviour condition

**Measured:** 141 labelled flows carry forward payload, on ports 80, 139, 445 and 123.
**Inferred:** these fit version-detection probes, but this was not confirmed.
Any flow between these hosts in the windows gets the label, whatever it contains. No attacker-
to-server benign flows fall in the unlabelled firewall-on period after round 1 (0 flows).

## 5. Infiltration - Portscan

**Documented:** the notebook's section is titled "5.3 NMAP + Portscan", within Infiltration.

| Round | UTC time | Rule | Flows (measured) | Ports |
|---|---|---|---:|---:|
| 1 | 17:00:31 to 17:00:45 | `172.16.0.1` to `.51`, source ports 50122 and 50133 | 955 | 954 |
| 2 | 17:33:30 to 17:34:04 | `.8` to `.5` | 2,019 | 1,004 |
| 3 | 18:05:14 to 18:46:04 | `.8` to 11 internal hosts, minus 2 packet-size exclusions | 68,793 | 1,100 |

**Comparison with Friday:** both are mostly TCP SYN traffic. Port diversity is alike, at about
1,000 ports. They differ in source and in detail: 97.7% of Thursday flows have
`FWD Init Win Bytes` = 1024, against 49.3% on Friday.

**Decision for review: keep the original label, and map the family to Portscan.**

- The original label is always preserved, and stays a **separate class** in multiclass.
- The family is used only for leave-one-family-out. Leaving Thursday's scans in training while
  holding out Friday's would be an easier test, because they share a tool and behaviour.
  Grouping them is the stricter choice.
- **Limitation:** rounds 2 and 3 come from a compromised internal host, so their context
  differs. The grouping describes traffic behaviour, not attack stage.

## 6. Protocol 0

All 1,510 records stay in the raw data and in the audit.

**Measured, all 1,510:** ports zero, payload zero, header lengths zero. They occur on all five days.

| Group | Flows | Labels | Evidence | Status |
|---|---:|---|---|---|
| ARP-like address bytes | 1,184 | Benign | One Flow ID, `8.6.0.1` to `8.0.6.4` | Strongly suspected non-IP |
| Multicast destination | 60 | Benign | `224.0.0.22`, `224.0.0.251` | Unresolved; IGMP is suspected for `.22` |
| Unexplained unicast | 266 | 264 benign, 2 Portscan | Mainly hosts to `192.168.10.3` | **Unresolved** |

**ARP evidence.** The two addresses spell eight consecutive bytes, `08 06 00 01 08 00 06 04`.
These match EtherType `0x0806` followed by the start of an ARP header (hardware type 1,
protocol `0x0800`, lengths 6 and 4). Also, the notebook calls the Flow ID
`8.0.6.4-8.6.0.1-0-0-0` an artefact. That ID is reversed from the one in the data: it matches
0 rows, while the observed form matches 1,184.

**This remains an inference, because no PCAP was inspected.** It gives the dataset no ability
to detect ARP spoofing.

**The two Portscan rows** come from the labelled source and destination. One falls in the
`sO` (IP protocol scan) window, which fits, though this is unconfirmed.

**Justification for excluding them from the primary IP-flow model:**

- These records have no port, payload or header information, so flow features describe nothing.
- At least 1,184 are probably not IP traffic at all.
- Exclusion removes 2 attack flows, which is reported.

**Sensitivity:** the `protocol_zero_included` scenario keeps them, and is ready for M5.

**Unresolved:** the nature of the 326 non-ARP-like records.

## 7. Header length corruption (new finding)

**Documented:** the notebook casts `Fwd Header Length` and `Bwd Header Length` to `int16`.

**Measured:** values span -32,708 to 32,748 (forward) and -32,764 to 32,680 (backward), never
exceeding the `int16` range. TCP flows with fewer than 20 header bytes per packet, which is
impossible: 461 forward, 657 backward. All of them have at least 728 packets, consistent with
overflow. UDP has none. All 603 ICMP flows report zero, so ICMP is excluded from the rule.

This **replaces my M2 hypothesis** about the cause, and shows corruption is wider than negative
values alone. A wrapped value that lands above the minimum cannot be detected. Lab data will
not wrap in the same way, which is a known difference between training and M8.

## 8. Other labelling code observations

- The notebook replaces only the text `Infinity` before `dropna()`. The 5 infinite values in
  the released data therefore survived it.
- Pull request #1, on traffic duplication removal, was merged and then reverted, according to
  the repository's commit log. I could not read its discussion, so its reasoning is unknown.
- The repository has no licence file.
