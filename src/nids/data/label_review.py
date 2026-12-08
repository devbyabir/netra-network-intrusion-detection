"""Compare the dataset's labels with the authors' published labelling rules.

Run with: python -m nids.data.label_review

This checks that labels follow the published rules and describes what those rules
capture. It is NOT independent ground-truth validation: that would need the original
PCAP files, which were not inspected.

Rule source: GintsEngelen/CNS2022_Code, commit f0ce502818e5,
Labelling/CICIDS2017_labelling_fixed_CICFlowMeter.ipynb.
"""

import json
import sys
from datetime import UTC, datetime

import numpy as np
import pandas as pd

from nids.config import Config, load_config
from nids.data.loading import SchemaError, load_all_days
from nids.data.preprocessing import impossible_header_mask
from nids.data.schema import ATTACKER_ADDRESS, FRIDAY_PORTSCAN_WINDOWS, SCAN_TARGET_ADDRESS
from nids.reproducibility import build_run_manifest, write_run_manifest
from nids.review.manifest import EvidenceProtectedError, refuse_after_protection

LABELLING_CODE_COMMIT = "f0ce502818e59e6cd062720ab2286c5ff6f2bdec"
ATTACKER = ATTACKER_ADDRESS
SERVER = SCAN_TARGET_ADDRESS
PORTSCAN_LABEL = "Portscan"
INFILTRATION_SCAN_LABEL = "Infiltration - Portscan"

# Window limits copied from the labelling notebook, in nanoseconds since the epoch (UTC).
INFILTRATION_SCAN_WINDOWS = {
    "round 1": (1499360431706755000, 1499360445728887000),
    "round 2": (1499362410884008000, 1499362444285175000),
    "round 3": (1499364314425162000, 1499366764331875000),
}

# Scan schedule from the UNB dataset page, which states no timezone. Adding 3 hours
# aligns it with the notebook's UTC windows (13:55 -> 16:55, 14:51 -> 17:51), so UTC-3
# is inferred here, not documented.
SCHEDULE_UTC_OFFSET_HOURS = 3
SCAN_SCHEDULE = {
    "firewall on": ("13:55", "14:36"),
    "sS": ("14:51", "14:54"),
    "sT": ("14:54", "14:57"),
    "sF": ("14:57", "15:00"),
    "sX": ("15:00", "15:03"),
    "sN": ("15:03", "15:06"),
    "sP": ("15:06", "15:08"),
    "sV": ("15:08", "15:11"),
    "sU": ("15:11", "15:13"),
    "sO": ("15:13", "15:16"),
    "sA": ("15:16", "15:19"),
    "sW": ("15:19", "15:22"),
    "sR": ("15:22", "15:25"),
    "sL": ("15:25", "15:26"),
    "sI": ("15:26", "15:28"),
    "b": ("15:28", "15:30"),
}


def in_window(timestamps: pd.Series, start_ns: int, end_ns: int) -> pd.Series:
    """Match the notebook's rule, which includes both limits."""
    start = pd.to_datetime(start_ns, unit="ns")
    end = pd.to_datetime(end_ns, unit="ns")
    return (timestamps >= start) & (timestamps <= end)


def friday_rule_mask(frame: pd.DataFrame) -> pd.Series:
    """Apply the published Friday Portscan rule: two windows, one source, one destination."""
    window = pd.Series(False, index=frame.index)
    for start, end in FRIDAY_PORTSCAN_WINDOWS.values():
        window |= in_window(frame["timestamp_parsed"], start, end)
    return (
        (frame["day"] == "friday")
        & window
        & (frame["Src IP"] == ATTACKER)
        & (frame["Dst IP"] == SERVER)
    )


def check_rule_reproduction(frame: pd.DataFrame) -> dict:
    """Confirm the published rule reproduces the released Friday Portscan labels."""
    rule = friday_rule_mask(frame)
    label = frame["Label"] == PORTSCAN_LABEL
    return {
        "rule_matches": int(rule.sum()),
        "labelled_portscan": int(label.sum()),
        "rule_and_label": int((rule & label).sum()),
        "rule_only": int((rule & ~label).sum()),
        "label_only": int((label & ~rule).sum()),
        "rule_only_labels": frame.loc[rule & ~label, "Label"].value_counts().to_dict(),
    }


def describe_flows(rows: pd.DataFrame) -> dict:
    packets = rows["Total Fwd Packet"] + rows["Total Bwd packets"]
    return {
        "flows": len(rows),
        "dst_ports": int(rows["Dst Port"].nunique()),
        "protocols": {int(k): int(v) for k, v in rows["Protocol"].value_counts().items()},
        "two_packet_share": float((packets == 2).mean()) if len(rows) else None,
        "with_syn_share": float((rows["SYN Flag Count"] > 0).mean()) if len(rows) else None,
        "with_rst_share": float((rows["RST Flag Count"] > 0).mean()) if len(rows) else None,
        "with_fin_share": float((rows["FIN Flag Count"] > 0).mean()) if len(rows) else None,
        "with_forward_payload": int((rows["Total Length of Fwd Packet"] > 0).sum()),
    }


def review_rounds(frame: pd.DataFrame) -> dict:
    labelled = frame[frame["Label"] == PORTSCAN_LABEL]
    result = {}
    for name, (start, end) in FRIDAY_PORTSCAN_WINDOWS.items():
        rows = labelled[in_window(labelled["timestamp_parsed"], start, end)]
        result[name] = describe_flows(rows)
    return result


def schedule_to_utc(clock: str) -> pd.Timestamp:
    local = pd.Timestamp(f"2017-07-07 {clock}:00")
    return local + pd.Timedelta(hours=SCHEDULE_UTC_OFFSET_HOURS)


def scan_window_names(timestamps: pd.Series) -> np.ndarray:
    """Name the published window containing each timestamp."""
    names = np.full(len(timestamps), "outside schedule", dtype=object)
    values = timestamps.to_numpy()
    for scan, (start, end) in SCAN_SCHEDULE.items():
        inside = (values >= schedule_to_utc(start).to_datetime64()) & (
            values < schedule_to_utc(end).to_datetime64()
        )
        names[inside] = scan
    return names


def review_scan_schedule(frame: pd.DataFrame) -> dict:
    """Count labelled flows in each published scan window."""
    labelled = frame[frame["Label"] == PORTSCAN_LABEL]
    times = labelled["timestamp_parsed"]
    result = {}
    for scan, (start, end) in SCAN_SCHEDULE.items():
        rows = labelled[(times >= schedule_to_utc(start)) & (times < schedule_to_utc(end))]
        result[scan] = describe_flows(rows)
    covered = sum(item["flows"] for item in result.values())
    return {"windows": result, "labelled_outside_schedule": len(labelled) - covered}


def review_unlabelled_scan_traffic(frame: pd.DataFrame) -> dict:
    """Look for scan-related flows the rule misses."""
    friday = frame[frame["day"] == "friday"]
    window = pd.Series(False, index=friday.index)
    for start, end in FRIDAY_PORTSCAN_WINDOWS.values():
        window |= in_window(friday["timestamp_parsed"], start, end)
    reverse = window & (friday["Src IP"] == SERVER) & (friday["Dst IP"] == ATTACKER)
    reverse_rows = friday[reverse]
    forward = (friday["Src IP"] == ATTACKER) & (friday["Dst IP"] == SERVER)
    benign_forward = friday[forward & (friday["Label"] == "BENIGN")]
    gap_start = schedule_to_utc("14:20")
    gap_end = schedule_to_utc("14:36")
    in_gap = benign_forward["timestamp_parsed"].between(gap_start, gap_end)
    return {
        "reverse_direction_flows_in_windows": len(reverse_rows),
        "reverse_direction_labels": reverse_rows["Label"].value_counts().to_dict(),
        "reverse_two_packet_flows": int(
            ((reverse_rows["Total Fwd Packet"] + reverse_rows["Total Bwd packets"]) == 2).sum()
        ),
        "benign_attacker_to_server_flows": len(benign_forward),
        "benign_attacker_to_server_top_ports": {
            int(k): int(v) for k, v in benign_forward["Dst Port"].value_counts().head(5).items()
        },
        "benign_attacker_to_server_in_late_firewall_on_period": int(in_gap.sum()),
    }


def review_single_packet_flows(frame: pd.DataFrame) -> dict:
    """Test the claim that single-packet flows were dropped during labelling."""
    packets = frame["Total Fwd Packet"] + frame["Total Bwd packets"]
    return {
        "rows": len(frame),
        "minimum_packets": int(packets.min()),
        "single_packet_flows": int((packets == 1).sum()),
        "two_packet_flows": int((packets == 2).sum()),
    }


def review_infiltration_scan(frame: pd.DataFrame) -> dict:
    """Compare Thursday's labelled scans with Friday's, to inform the family decision."""
    thursday = frame[frame["Label"] == INFILTRATION_SCAN_LABEL]
    friday = frame[frame["Label"] == PORTSCAN_LABEL]
    rounds = {}
    for name, (start, end) in INFILTRATION_SCAN_WINDOWS.items():
        rows = thursday[in_window(thursday["timestamp_parsed"], start, end)]
        item = describe_flows(rows)
        item["sources"] = rows["Src IP"].value_counts().to_dict()
        item["destinations"] = int(rows["Dst IP"].nunique())
        rounds[name] = item
    return {
        "rounds": rounds,
        "outside_rounds": len(thursday) - sum(item["flows"] for item in rounds.values()),
        "thursday": describe_flows(thursday),
        "friday": describe_flows(friday),
        "thursday_window_1024_share": float((thursday["FWD Init Win Bytes"] == 1024).mean()),
        "friday_window_1024_share": float((friday["FWD Init Win Bytes"] == 1024).mean()),
    }


def classify_protocol_zero(frame: pd.DataFrame) -> pd.Series:
    """Group Protocol 0 records by what their addresses suggest."""
    rows = frame[frame["Protocol"] == 0]
    groups = pd.Series("unexplained unicast", index=rows.index)
    groups[rows["Dst IP"].str.startswith("224.")] = "multicast destination"
    groups[(rows["Src IP"] == "8.6.0.1") & (rows["Dst IP"] == "8.0.6.4")] = "ARP-like address bytes"
    return groups


def review_protocol_zero(frame: pd.DataFrame) -> dict:
    """Describe Protocol 0 records. All of them are preserved in the raw data."""
    rows = frame[frame["Protocol"] == 0]
    groups = classify_protocol_zero(frame)
    summary = {}
    for name, members in rows.groupby(groups):
        summary[name] = {
            "flows": len(members),
            "labels": members["Label"].value_counts().to_dict(),
            "top_pairs": (members["Src IP"] + " -> " + members["Dst IP"])
            .value_counts()
            .head(4)
            .to_dict(),
            "days_present": int(members["day"].nunique()),
        }
    return {
        "flows": len(rows),
        "groups": summary,
        "all_ports_zero": bool(((rows["Src Port"] == 0) & (rows["Dst Port"] == 0)).all()),
        "all_payload_zero": bool(
            (rows["Total Length of Fwd Packet"] + rows["Total Length of Bwd Packet"] == 0).all()
        ),
        "all_headers_zero": bool(
            ((rows["Fwd Header Length"] == 0) & (rows["Bwd Header Length"] == 0)).all()
        ),
        "published_artefact_flow_id_rows": int((frame["Flow ID"] == "8.0.6.4-8.6.0.1-0-0-0").sum()),
        "reversed_artefact_flow_id_rows": int((frame["Flow ID"] == "8.6.0.1-8.0.6.4-0-0-0").sum()),
        "portscan_rows": rows.loc[
            rows["Label"] == PORTSCAN_LABEL, ["Timestamp", "Src IP", "Dst IP"]
        ].to_dict("records"),
    }


def review_header_overflow(frame: pd.DataFrame) -> dict:
    result = {}
    for side, header, packets in (
        ("forward", "Fwd Header Length", "Total Fwd Packet"),
        ("backward", "Bwd Header Length", "Total Bwd packets"),
    ):
        mask = impossible_header_mask(frame, header, packets)
        result[side] = {
            "minimum": int(frame[header].min()),
            "maximum": int(frame[header].max()),
            "negative": int((frame[header] < 0).sum()),
            "impossible": int(mask.sum()),
            "impossible_by_label": frame.loc[mask, "Label"].value_counts().head(6).to_dict(),
        }
    return result


def run_review(frame: pd.DataFrame) -> dict:
    return {
        "labelling_code_commit": LABELLING_CODE_COMMIT,
        "rule_reproduction": check_rule_reproduction(frame),
        "rounds": review_rounds(frame),
        "scan_schedule": review_scan_schedule(frame),
        "unlabelled_scan_traffic": review_unlabelled_scan_traffic(frame),
        "single_packet_flows": review_single_packet_flows(frame),
        "infiltration_scan": review_infiltration_scan(frame),
        "protocol_zero": review_protocol_zero(frame),
        "header_overflow": review_header_overflow(frame),
    }


def to_plain(value: object) -> object:
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"Cannot save value of type {type(value).__name__}")


def save_results(results: dict, config: Config) -> str:
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output = config.paths.results / "label_review" / run_id
    output.mkdir(parents=True)
    with (output / "label_review.json").open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, default=to_plain)
    manifest = build_run_manifest(
        config.seed,
        config.source_path,
        dataset=config.dataset,
        split_strategy="none (label review only)",
    )
    write_run_manifest(manifest, output / "manifest.json")
    return run_id


def main() -> int:
    config = load_config()
    try:
        refuse_after_protection(config.paths.results, "The label review")
    except EvidenceProtectedError as error:
        print(f"[FAIL] {error}")
        return 1
    try:
        frame = load_all_days(config.paths.data_raw / config.dataset.extract_dir)
    except (SchemaError, OSError) as error:
        print(f"[FAIL] {error}")
        return 1
    run_id = save_results(run_review(frame), config)
    print(f"Label review complete. Saved to results/label_review/{run_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
