# NETRA | Network Threat Intelligence

Course submission for Network Security Technology (244127), Zhengzhou University.
Author: Md Abir Ahmmed.

NETRA combines an offline intrusion detection benchmark study with a Streamlit interface demonstration. The interface presents nine illustrative flow records across Command Center, Network Traffic Analytics, Threat Alerts, and Flow Explorer. It does not run the benchmark models.

## Run the interface

```text
python -m venv .venv/preview
.venv\preview\Scripts\python.exe -m pip install -r apps/netra_preview/requirements.txt
.venv\preview\Scripts\python.exe -m streamlit run apps/netra_preview/preview_app.py
```

For Streamlit Community Cloud, select branch `main` and entrypoint `apps/netra_preview/preview_app.py`. App dependencies are declared beside the entrypoint. Root requirements are for offline research. The dashboard reads its tracked fixtures beside the entrypoint and does not need datasets, model artifacts, or local secrets.

## Verification status

The dashboard data is illustrative. The dashboard entrypoint, local modules,
and fixture file are tracked. A fresh local environment was created, but its
dependency install could not reach the package index. Dashboard launch, page
rendering, and Community Cloud execution remain unverified for this checkout.
The Sandbox requires the two original M5 artifacts listed below. They are
absent from this checkout, so inference was not rerun.

## Submission materials

- [Final course report](docs/FINAL_REPORT.md)
- [Dataset provenance](docs/data_card.md)
- [Experiment design](docs/preprocessing_design.md)
- [Scoring results](docs/m5_v2_result_tables.md)
- [Evidence and limitations](docs/claims_register.md)

The research source and configuration are provided for inspection. Raw data, captures, fitted models and generated run outputs are excluded from this release.

## Run the local Model Sandbox

Use Python 3.14.7 with Tkinter and the versions listed in
`apps/netra_sandbox/requirements.txt`. From the repository root on Windows:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r apps/netra_sandbox/requirements.txt
.venv\Scripts\python.exe -B apps/netra_sandbox/sandbox.py .
```

The final argument is the artifact root. Place the original verified M5
`core__primary__binary__friday_calibrated__random_forest__primary__seed42.joblib`
under `models/m5/` and the same basename with a `.json` extension under
`results/m5_v2/thresholds/`. If an approved artifact root already contains
those files, pass it instead of `.`. Keep these artifacts out of Git.
Direct execution does not require a PowerShell script policy change.

Select a synthetic flow and click **Analyze Flow**. The label shows its score,
threshold and review flag. The Streamlit Preview has a separate entrypoint.
