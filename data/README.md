# Data policy

This folder holds local data only. Git ignores its contents, apart from this file
and the `.gitkeep` placeholders.

| Folder | Contents |
|---|---|
| `raw/` | Downloaded files, never edited |
| `interim/` | Intermediate outputs from cleaning |
| `processed/` | Model-ready data |

## Getting the data

The project uses the improved CIC-IDS-2017 flows (CNS 2022 release). The data is not
included in this repository. Download and verify it from the project root:

```powershell
.venv\Scripts\python -I -m nids.data.acquire
```

The command stops with an error if the size, SHA-256 or any file CRC-32 does not match
`configs/default.toml`. It needs about 1.4 GiB of disk space.

Source, attribution and usage terms are in [docs/data_card.md](../docs/data_card.md).
Please cite the listed papers if you use this data.

Datasets and packet captures must never be committed or redistributed.
