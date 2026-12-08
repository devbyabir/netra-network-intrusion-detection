# NETRA | Network Threat Intelligence

Network Security Technology (244127), Zhengzhou University. Author: Md Abir Ahmmed.

[Open the live dashboard](https://netra-ids-abir.streamlit.app)

NETRA pairs an offline intrusion detection benchmark with a dashboard for exploring network flows. The dashboard includes a traffic overview, protocol charts, example alerts, and a searchable flow table. It uses nine illustrative records and runs no model.

## Run locally

From the repository root in Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r apps/netra_preview/requirements.txt
.venv\Scripts\python.exe -m streamlit run apps/netra_preview/preview_app.py
```

## Project structure

- `apps/netra_preview/` — dashboard and sample records.
- `apps/netra_sandbox/` — local Random Forest scoring demo for synthetic flows.
- `src/nids/` and `configs/` — benchmark code and experiment settings.
- `docs/` — [course report](docs/FINAL_REPORT.md) and [benchmark results](docs/m5_v2_result_tables.md).

## Limitations

The benchmark results describe the evaluated testbed and diagnostic splits. The local Sandbox requires the original M5 model bundle and its threshold JSON under `models/m5/` and `results/m5_v2/thresholds/` respectively. Those files are not included.
