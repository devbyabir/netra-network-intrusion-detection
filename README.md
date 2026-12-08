# NETRA | Network Threat Intelligence

Course submission for Network Security Technology (244127), Zhengzhou University.
Author: Md Abir Ahmmed.

NETRA combines an offline intrusion detection benchmark study with a Streamlit interface demonstration. The interface presents nine illustrative flow records across Command Center, Network Traffic Analytics, Threat Alerts, and Flow Explorer. It does not run the benchmark models.

## Run the interface

```text
python -m pip install -r apps/netra_preview/requirements.txt
python -m streamlit run apps/netra_preview/preview_app.py
```

For Streamlit Community Cloud, select branch `main` and entrypoint `apps/netra_preview/preview_app.py`. App dependencies are declared beside the entrypoint. Root requirements are for offline research.

## Submission materials

- [Final course report](docs/FINAL_REPORT.md)
- [Dataset provenance](docs/data_card.md)
- [Experiment design](docs/preprocessing_design.md)
- [Scoring results](docs/m5_v2_result_tables.md)
- [Evidence and limitations](docs/claims_register.md)

The research source and configuration are provided for inspection. Raw data, captures, fitted models and generated run outputs are excluded from this release.

## Run the local Model Sandbox

From this repository in PowerShell, run `./run-sandbox.ps1 -ProjectRoot '<original NETRA project path>'`.
The launcher uses the existing research environment and its local, hash-verified model and threshold artifacts.
Select one of the three synthetic flows and click **Analyze Flow** to see its score, threshold and flag.
The Streamlit Preview and local Sandbox have separate entrypoints.
