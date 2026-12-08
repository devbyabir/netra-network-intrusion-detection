# Data Card: Improved CIC-IDS-2017

## 1. Pre-download verification (recorded 2026-11-04, before any download)

| Item | Value | How it was verified |
|---|---|---|
| Source URL | `https://intrusion-detection.distrinet-research.be/CNS2022/Datasets/CICIDS2017_improved.zip` | Publisher's download page, directory listing |
| Authors | Lisa Liu, Gints Engelen, Timothy Lynar, Daryl Essam, Wouter Joosen | Companion site |
| Publisher | imec-DistriNet, KU Leuven, and collaborators | Companion site |
| Version | `CICIDS2017_improved.zip`, the CNS 2022 release. No version number is published | Server listing |
| Release date | Last modified 2023-04-27 14:41:35 GMT | HTTP `Last-Modified` |
| Server ETag | `"147a2455-5fa525a6eab30"` | HTTP header |
| Archive size | 343,549,013 bytes (327.6 MiB) | HTTP `Content-Length`, confirmed by a range request |
| Extracted size | 1,152,270,765 bytes (1.07 GiB), exact | Zip central directory, read by range request without downloading |
| Published SHA-256 | **None.** The site publishes no checksum file | Directory listing and common filenames checked |
| Usage terms | **No licence stated** on the pages checked | See section 3 |

### Archive contents (from the zip central directory)

| File | Compressed bytes | Uncompressed bytes | CRC-32 |
|---|---:|---:|---|
| `monday.csv` | 66,068,274 | 207,875,155 | `e08d4445` |
| `tuesday.csv` | 56,074,903 | 178,397,720 | `df090cf7` |
| `wednesday.csv` | 89,163,460 | 291,290,505 | `f5b1c8f4` |
| `thursday.csv` | 54,809,596 | 189,519,159 | `fe95440c` |
| `friday.csv` | 77,431,866 | 285,188,226 | `2acdecd2` |

### Which release this is

**Accepted in the Milestone 2 review:** the CNS 2022 improved CIC-IDS-2017 release by Liu,
Engelen, Lynar, Essam and Joosen. No other version may be substituted.

Two works from this research group are involved:

- **Engelen, Rimmer and Joosen (WTMC 2021)** found the original problems and fixed the flow tool.
- **Liu, Engelen, Lynar, Essam and Joosen (CNS 2022)** published the later dataset.

The WTMC 2021 page, updated 18 November 2022, directs readers to the CNS 2022 work
for the most recent version, with improved labelling and additional features. The
"Attempted" labels exist in that release, so it is the release used here. Citing both
papers is appropriate.

### Checksum limitation

**The SHA-256 was computed by this project after acquisition. The publisher did not supply
it.** It is not a publisher-verified checksum.

Because the publisher gives no SHA-256, the value in `configs/default.toml` is
trust-on-first-use. It proves later copies match the first download, not that the first
download matches the publisher's original. As an independent check, the first download
is compared with the size and CRC-32 values above, which were read separately from the
server.

### First-download verification (2026-11-04)

| Check | Result |
|---|---|
| SHA-256 (pinned) | `97fdb91d339e2d8cf5627f981b831e5e7e400b981c58181c451a38fd03c48883` |
| Independent hash with `sha256sum` | Identical |
| Size against pre-download value | Matched |
| All five CRC-32 values against pre-download values | Matched |

## 2. Storage and memory requirements

| Resource | Value | Basis |
|---|---|---|
| Disk for archive and CSVs | About 1.4 GiB | Measured |
| Disk with processed copies | Under 3 GiB | Estimate |
| Memory for one day | 0.25 to 0.43 GiB | Measured in the audit |
| Memory for all days with audit columns | 1.71 GiB | Measured in the audit |

Peak process memory during the audit was not measured.

## 2a. Contents

2,099,976 flows, 91 columns, five capture days from 2017-07-03 to 2017-07-07. See
[dataset_audit.md](dataset_audit.md).

## 2b. Download and verify

```bash
.venv/Scripts/python -I -m nids.data.acquire
```

This downloads the archive if needed, checks its size, SHA-256 and file CRC-32 values, and
extracts only the expected files to `data/raw/cicids2017_improved/`. To reproduce the audit:

```bash
.venv/Scripts/python -I -m nids.data.audit
```

## 3. Usage terms and attribution

No licence was found on the companion site pages or the code repository. Until the
authors clarify this:

- Use the data for academic research only.
- Never redistribute it. This repository links to the source and commits no data.
- **No redistribution licence is claimed.** None was found.
- Cite the works below.

**Required citations:**

- L. Liu, G. Engelen, T. Lynar, D. Essam, W. Joosen. "Error Prevalence in NIDS Datasets: A Case Study on CIC-IDS-2017 and CSE-CIC-IDS-2018." IEEE CNS 2022, pp. 254-262.
- G. Engelen, V. Rimmer, W. Joosen. "Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study." IEEE SPW 2021, pp. 7-12.
- I. Sharafaldin, A. H. Lashkari, A. A. Ghorbani. "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization." ICISSP 2018. The UNB dataset page asks for this citation.
