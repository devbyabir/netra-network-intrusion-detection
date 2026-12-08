# NETRA | Network Threat Intelligence

Network Security Technology (244127), Zhengzhou University. Author: Md Abir Ahmmed.

[Open the live dashboard](https://netra-ids-abir.streamlit.app)

NETRA pairs an offline intrusion detection benchmark with a dashboard for exploring network flows. The dashboard includes a traffic overview, protocol charts, example alerts, and a searchable flow table. The charts use nine illustrative records. Live Test runs the bundled Random Forest on synthetic flows and reports a score, threshold, and review flag.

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

The benchmark results describe the evaluated testbed and diagnostic splits. Live Test uses the M5 model and threshold bundled in `apps/netra_preview/model/`. The desktop Sandbox expects those artifacts under `models/m5/` and `results/m5_v2/thresholds/` when launched without the browser. A flag is a suggestion to review the flow.
