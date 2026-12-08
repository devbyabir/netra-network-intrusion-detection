# NETRA | Final Course Project Report

**Intelligent Network Intrusion Detection and Threat Analysis Using Machine Learning**
Md Abir Ahmmed · Zhengzhou University · Network Security Technology (244127)

## Abstract

NETRA evaluates supervised intrusion detection on network flow records and demonstrates an analyst dashboard for exploring flow and alert information. The course release contains the offline benchmark implementation, documented results, and a Streamlit interface. The study found that alert rates depend on the split, seed and definition of benign traffic. The dashboard illustrates how an analyst can inspect alerts and underlying flows using a fixed collection of sample records.

## 1. Objective and scope

The project addresses two tasks: measuring the behaviour of flow classifiers under a defined offline benchmark and presenting network security information in an interactive interface. The benchmark and dashboard are separate components. The reported metrics come from the offline experiments. The dashboard computes its display from nine illustrative records with documentation IP addresses.

## 2. Dataset and experimental design

The study used the improved CIC-IDS-2017 release described by Liu et al. (CNS 2022). The [data card](data_card.md) records provenance and attribution. Dataset and label audits informed the feature and label policies. The [preprocessing design](preprocessing_design.md) documents time-based partitioning, feature preparation and how thresholds were chosen. Friday data was reused during development and serves as diagnostic evidence. The nominal 1% false-positive target is a provisional experimental operating point.

Six baseline models were evaluated. Follow-up experiments examined feature and threshold sensitivity, variation across seeds, and the handling of attempted or ambiguous traffic. The revised scoring procedure records how threshold ties affect flags and compares repeated scores on the recorded environment.

## 3. Results

| Finding | Recorded result | Interpretation |
| --- | --- | --- |
| Random Forest on the Friday calibrated split | 1.198% dataset-labelled benign false-positive rate and 2.515% combined non-attack alert rate, averaged across three seeds | The two percentages use different populations. |
| Portscan timing sensitivity | Random Forest recall on the Friday holdout fell from 0.9984 to 0.0021 when timing features were removed | Strong dependence on timing features in this benchmark setting. |
| Binary scoring repeatability | 276 of 276 binary jobs matched across the two full scoring v2 runs | Evidence is limited to the recorded environment and binary jobs. |

See the [scoring tables](m5_v2_result_tables.md) and [claims register](claims_register.md) for the full conditions. Random Forest remains a provisional candidate. The benchmark did not establish a final model selection or effectiveness on an independent network.

## 4. Interface and use

The Command Center summarizes the fixture records. Network Traffic Analytics visualizes their distributions. Threat Alerts displays illustrative alert records. Flow Explorer filters records by endpoint or flow ID, protocol, and severity. Users can switch between light and dark appearance. Each view identifies the data as illustrative. The dashboard views use illustrative records. The separate Live Test page runs the bundled M5 model on synthetic inputs and displays the score, threshold and review flag. The website does not capture packets or accept dataset uploads.

## 5. Conclusion

The course submission delivers the offline benchmark analysis and an interactive interface demonstration. The benchmark documents how split design, threshold choice and feature sensitivity affect interpretation. Its conclusions apply to the evaluated testbed and diagnostic splits. The interface demonstrates how recorded flow and alert information can be presented for inspection.

## Appendix A. Local Model Sandbox

The local Sandbox accepts one of three independently designed synthetic flow examples. Each example
supplies protocol, duration, directional packet counts and a fixed packet size. It expands these
values into the model's 77-column schema. Derived fields include packet and byte rates. Unspecified
example features are set to zero. The retained fitted pipeline provides preprocessing, and the
Random Forest is scored in a fixed order using its recorded M5 threshold. Model and threshold
bytes are checked against their recorded SHA-256 digests before use.

| Synthetic input | Score | Threshold | Output |
| --- | ---: | ---: | --- |
| Small UDP exchange | 0.09082212 | 0.01891298 | Flagged |
| Sustained UDP exchange | 0.25274202 | 0.01891298 | Flagged |
| Short TCP observation | 0.06852643 | 0.01891298 | Flagged |

All three examples exceeded the threshold. Their different scores demonstrate input-dependent
inference in the interface. The flags carry no ground truth and provide no performance estimate.
An analyst can use the score and threshold to understand why a flow entered the review queue.
The application does not inspect live network traffic. External lab validation and final model
selection are outside the demonstrated scope.
