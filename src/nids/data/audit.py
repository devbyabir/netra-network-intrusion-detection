"""Audit the dataset before any modelling.

Run with: python -m nids.data.audit

The audit only describes the data. It trains no model and changes no data. The
single-feature AUC scores are rank statistics used to spot suspicious columns.
"""

import hashlib
import ipaddress
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from nids.config import Config, load_config
from nids.data.audit_report import render_tables
from nids.data.loading import SchemaError as AuditError
from nids.data.loading import load_day
from nids.data.schema import (
    ATTACK_FAMILIES,
    ATTEMPTED_CATEGORIES,
    BENIGN_LABEL,
    DAY_DATES,
    EXPECTED_COLUMNS,
    FEATURE_SCHEMA_VERSION,
    IDENTIFIER_COLUMNS,
    NOT_ATTEMPTED,
    base_label,
    feature_columns,
    is_attempted,
    timing_columns,
)
from nids.reproducibility import build_run_manifest, write_run_manifest
from nids.review.manifest import EvidenceProtectedError, refuse_after_protection

RUN_GAP_MINUTES = 10  # A pause this long between flows of a class starts a new attack run.
MIN_TEST_FLOWS = 30  # Below this, a per-class test score is too noisy to report as a rate.
TIME_BLOCK_TRAIN_SHARE = 0.6
TIME_BLOCK_VALIDATION_SHARE = 0.2
SHORTCUT_MIN_CLASS_FLOWS = 30
SHORTCUT_MIN_COVERAGE = 0.5
SHORTCUT_MAX_BENIGN_SHARE = 0.001
HIGH_CORRELATION = 0.999
TCP_PROTOCOL = 6
ATTACKER_ADDRESS = "172.16.0.1"  # External attacker address, per the dataset documentation.


def add_derived_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Add the helper columns every check relies on."""
    labels = frame["Label"].astype(str)
    frame["base_label"] = labels.map(base_label)
    frame["attempted"] = labels.map(is_attempted)
    frame["family"] = frame["base_label"].map(ATTACK_FAMILIES)
    frame["is_benign"] = labels == BENIGN_LABEL
    frame["timestamp_parsed"] = pd.to_datetime(frame["Timestamp"], errors="coerce")
    return frame


def count_csv_records(path: Path) -> int:
    """Count data lines independently of pandas, to detect silently lost rows."""
    with path.open("rb") as file:
        return sum(1 for _ in file) - 1


def audit_files(folder: Path) -> tuple[pd.DataFrame, dict]:
    """Load every day and record the structure of each file."""
    frames, files = [], {}
    for day in DAY_DATES:
        path = folder / f"{day}.csv"
        started = time.perf_counter()
        frame = load_day(path, day)
        files[day] = {
            "bytes": path.stat().st_size,
            "rows": len(frame),
            "csv_records": count_csv_records(path),
            "columns": len(EXPECTED_COLUMNS),
            "memory_gib": round(frame.memory_usage(deep=True).sum() / 1024**3, 3),
            "load_seconds": round(time.perf_counter() - started, 1),
        }
        frames.append(frame)
    return add_derived_columns(pd.concat(frames, ignore_index=True)), files


def audit_dtypes(frame: pd.DataFrame) -> dict:
    return {column: str(frame[column].dtype) for column in EXPECTED_COLUMNS}


def audit_labels(frame: pd.DataFrame) -> dict:
    """Count labels by day, and measure imbalance among the primary classes."""
    by_day = frame.groupby(["Label", "day"]).size().unstack(fill_value=0)
    primary = frame.loc[~frame["attempted"], "Label"].value_counts()
    attacks = primary.drop(BENIGN_LABEL, errors="ignore")
    unmapped = frame.loc[~frame["is_benign"] & frame["family"].isna(), "Label"].unique()
    return {
        "unmapped_labels": sorted(unmapped.tolist()),
        "by_day": {label: row.to_dict() for label, row in by_day.iterrows()},
        "total_flows": len(frame),
        "primary_counts": primary.to_dict(),
        "family_counts": frame.loc[~frame["attempted"], "family"].value_counts().to_dict(),
        "benign_flows": int(frame["is_benign"].sum()),
        "attack_flows_primary": int(attacks.sum()),
        "attempted_flows": int(frame["attempted"].sum()),
        "attack_share_primary": float(attacks.sum() / primary.sum()),
        "largest_to_smallest_class_ratio": float(primary.max() / primary.min()),
    }


def audit_attempted(frame: pd.DataFrame) -> dict:
    """Check the two Attempted indicators agree, and count flows by reason."""
    category = frame["Attempted Category"]
    attempted = frame.loc[frame["attempted"]]
    table = attempted.groupby(["base_label", "Attempted Category"]).size()
    return {
        "suffix_without_category": int((frame["attempted"] & (category == NOT_ATTEMPTED)).sum()),
        "category_without_suffix": int((~frame["attempted"] & (category != NOT_ATTEMPTED)).sum()),
        "unknown_categories": sorted(
            int(value)
            for value in category.unique()
            if value != NOT_ATTEMPTED and value not in ATTEMPTED_CATEGORIES
        ),
        "by_category": {
            f"{int(key)}: {ATTEMPTED_CATEGORIES.get(int(key), 'unknown')}": int(value)
            for key, value in attempted["Attempted Category"].value_counts().sort_index().items()
        },
        "by_label_and_category": [
            {"label": label, "category": int(code), "flows": int(count)}
            for (label, code), count in table.items()
        ],
        "share_of_all_attack_labelled_flows": float(
            len(attempted) / max((~frame["is_benign"]).sum(), 1)
        ),
    }


def audit_missing(frame: pd.DataFrame) -> dict:
    """Count NaN and infinity per column, and which classes they affect."""
    numeric = frame[list(EXPECTED_COLUMNS)].select_dtypes("number")
    infinite = np.isinf(numeric).sum()
    missing = frame[list(EXPECTED_COLUMNS)].isna().sum()
    bad_rows = numeric.isna().any(axis=1) | np.isinf(numeric).any(axis=1)
    return {
        "nan_by_column": {key: int(value) for key, value in missing[missing > 0].items()},
        "infinity_by_column": {key: int(value) for key, value in infinite[infinite > 0].items()},
        "rows_affected": int(bad_rows.sum()),
        "rows_affected_by_label": frame.loc[bad_rows, "Label"].value_counts().to_dict(),
    }


def invalid_addresses(values: pd.Series) -> list[str]:
    invalid = []
    for value in values.dropna().unique():
        try:
            ipaddress.ip_address(value)
        except ValueError:
            invalid.append(str(value))
    return invalid


def audit_validity(frame: pd.DataFrame) -> dict:
    """Look for records that cannot be correct or that need explaining."""
    features = frame[feature_columns()]
    numeric = features.select_dtypes("number")
    negatives = (numeric < 0).sum()
    expected_dates = frame["day"].map(DAY_DATES)
    actual_dates = frame["timestamp_parsed"].dt.strftime("%Y-%m-%d")
    total_packets = frame["Total Fwd Packet"] + frame["Total Bwd packets"]
    return {
        "negative_values_by_column": {
            key: int(value) for key, value in negatives[negatives > 0].items()
        },
        "constant_columns": [
            column for column in numeric.columns if numeric[column].nunique(dropna=False) == 1
        ],
        "invalid_source_addresses": invalid_addresses(frame["Src IP"])[:20],
        "invalid_destination_addresses": invalid_addresses(frame["Dst IP"])[:20],
        "ports_out_of_range": int(
            (~frame["Src Port"].between(0, 65535) | ~frame["Dst Port"].between(0, 65535)).sum()
        ),
        "protocol_counts": {
            int(key): int(value) for key, value in frame["Protocol"].value_counts().items()
        },
        "unparsable_timestamps": int(frame["timestamp_parsed"].isna().sum()),
        "timestamps_outside_file_day": int((actual_dates != expected_dates).sum()),
        "zero_packet_flows": int((total_packets == 0).sum()),
        "zero_duration_flows": int((frame["Flow Duration"] == 0).sum()),
        "packet_length_max_below_min": int(
            (frame["Packet Length Max"] < frame["Packet Length Min"]).sum()
        ),
        "duplicate_ids_within_day": int(frame.duplicated(["day", "id"]).sum()),
        "duplicate_ids_across_days": int(frame.duplicated("id").sum()),
    }


def row_hashes(frame: pd.DataFrame, columns: list[str]) -> pd.Series:
    """Return a 64-bit hash per row, far cheaper than comparing 80+ columns directly."""
    return pd.util.hash_pandas_object(frame[columns], index=False)


def audit_duplicates(frame: pd.DataFrame) -> dict:
    """Measure duplicates at two levels.

    A record duplicate repeats everything except the row number. A feature duplicate
    looks identical to a model, because identifiers are not features. Feature duplicates
    are the ones that can leak across a train/test boundary.
    """
    record_columns = [column for column in EXPECTED_COLUMNS if column != "id"]
    record_hash = row_hashes(frame, record_columns)
    feature_hash = row_hashes(frame, feature_columns())

    grouped = frame.assign(feature_hash=feature_hash).groupby("feature_hash", sort=False)
    per_hash = pd.DataFrame(
        {
            "size": grouped.size(),
            "labels": grouped["Label"].nunique(),
            "classes": grouped["is_benign"].nunique(),
            "days": grouped["day"].nunique(),
        }
    )
    repeated = per_hash[per_hash["size"] > 1]
    extra_copies = frame.assign(duplicate=feature_hash.duplicated())
    class_table = extra_copies.groupby("Label")["duplicate"].agg(["sum", "mean"])
    conflict_hashes = per_hash.index[per_hash["classes"] > 1]
    conflict_rows = frame[feature_hash.isin(conflict_hashes)]
    return {
        "record_duplicates": int(record_hash.duplicated().sum()),
        "feature_duplicate_rows": int(feature_hash.duplicated().sum()),
        "feature_duplicate_share": float(feature_hash.duplicated().mean()),
        "unique_feature_vectors": int(len(per_hash)),
        "repeated_vectors": int(len(repeated)),
        "vectors_on_multiple_days": int((per_hash["days"] > 1).sum()),
        "rows_in_multi_day_vectors": int(per_hash.loc[per_hash["days"] > 1, "size"].sum()),
        "vectors_with_multiple_labels": int((per_hash["labels"] > 1).sum()),
        "vectors_with_benign_and_attack": int(len(conflict_hashes)),
        "rows_in_benign_attack_conflicts": int(len(conflict_rows)),
        "conflict_rows_by_label": conflict_rows["Label"].value_counts().to_dict(),
        "by_label": {
            label: {"duplicates": int(row["sum"]), "share": float(row["mean"])}
            for label, row in class_table.iterrows()
        },
    }


def audit_zero_payload_selection(frame: pd.DataFrame) -> dict:
    """Measure whether excluding Attempted flows makes zero-byte flows look benign.

    Attempted category 0 is defined by the forward length being zero. Removing those
    flows could leave attacks that never have zero forward bytes, turning this feature
    into a rule created by the exclusion rather than by attack behaviour.
    """
    zero = frame["Total Length of Fwd Packet"] == 0
    groups = {
        "benign": frame["is_benign"],
        "confirmed_attack": ~frame["is_benign"] & ~frame["attempted"],
        "attempted": frame["attempted"],
    }
    result = {
        name: {"flows": int(mask.sum()), "zero_forward_bytes": int((mask & zero).sum())}
        for name, mask in groups.items()
    }
    confirmed = groups["confirmed_attack"]
    result["zero_forward_confirmed_by_label"] = (
        frame.loc[confirmed & zero, "Label"].value_counts().to_dict()
    )
    return result


def concentration(values: pd.Series) -> dict:
    counts = values.value_counts()
    return {
        "distinct": int(len(counts)),
        "top_value": str(counts.index[0]),
        "top_share": float(counts.iloc[0] / len(values)),
    }


def audit_identity(frame: pd.DataFrame) -> dict:
    """Show how strongly each class is tied to specific hosts and ports."""
    result = {}
    primary = frame[~frame["attempted"]]
    for label, rows in primary.groupby("Label"):
        result[label] = {
            "flows": len(rows),
            "src_ip": concentration(rows["Src IP"]),
            "dst_ip": concentration(rows["Dst IP"]),
            "dst_port": concentration(rows["Dst Port"]),
        }
    return result


def audit_univariate_auc(frame: pd.DataFrame) -> dict:
    """Score each numeric column alone for separating attack from benign.

    0.5 means no signal, and 1.0 or 0.0 means perfect separation. Separation is
    reported as max(auc, 1 - auc). A high score on an identifier is direct evidence
    that the column must not reach a model.
    """
    primary = frame[~frame["attempted"]]
    target = (~primary["is_benign"]).to_numpy()
    candidates = [
        column
        for column in primary[list(EXPECTED_COLUMNS)].select_dtypes("number").columns
        if column != "Attempted Category"
    ]
    scores = {}
    for column in candidates:
        values = primary[column].replace([np.inf, -np.inf], np.nan)
        usable = values.notna().to_numpy()
        if values[usable].nunique() < 2:
            continue
        auc = roc_auc_score(target[usable], values[usable])
        scores[column] = float(max(auc, 1 - auc))

    epoch = primary["timestamp_parsed"].astype("int64").to_numpy()
    time_auc = roc_auc_score(target, epoch)
    scores["Timestamp (as number)"] = float(max(time_auc, 1 - time_auc))
    ordered = dict(sorted(scores.items(), key=lambda item: item[1], reverse=True))
    return {
        "top_features": dict(list(ordered.items())[:20]),
        "identifiers": {
            key: value
            for key, value in ordered.items()
            if key in IDENTIFIER_COLUMNS or key.startswith("Timestamp") or key == "Dst Port"
        },
    }


def audit_value_shortcuts(frame: pd.DataFrame) -> list[dict]:
    """Find single exact values that cover much of an attack class but almost no benign flows.

    These mirror the published finding that DoS Hulk can be filtered by a few exact
    byte counts. They suggest the testbed rather than the attack in general.
    """
    primary = frame[~frame["attempted"]]
    benign = primary[primary["is_benign"]]
    features = [c for c in primary[feature_columns()].select_dtypes("number").columns]
    benign_counts = {column: benign[column].value_counts() for column in features}
    findings = []
    for label, rows in primary[~primary["is_benign"]].groupby("Label"):
        if len(rows) < SHORTCUT_MIN_CLASS_FLOWS:
            continue
        for column in features:
            counts = rows[column].value_counts()
            value, flows = counts.index[0], int(counts.iloc[0])
            coverage = flows / len(rows)
            benign_share = benign_counts[column].get(value, 0) / len(benign)
            if coverage >= SHORTCUT_MIN_COVERAGE and benign_share <= SHORTCUT_MAX_BENIGN_SHARE:
                findings.append(
                    {
                        "label": label,
                        "feature": column,
                        "value": float(value),
                        "class_coverage": float(coverage),
                        "benign_share": float(benign_share),
                    }
                )
    return sorted(findings, key=lambda item: (item["label"], -item["class_coverage"]))


def count_runs(timestamps: pd.Series) -> int:
    gaps = timestamps.sort_values().diff()
    return int((gaps > pd.Timedelta(minutes=RUN_GAP_MINUTES)).sum()) + 1


def audit_time(frame: pd.DataFrame) -> dict:
    """Locate each class in time, since split design depends on this."""
    table = {}
    for label, rows in frame[~frame["attempted"]].groupby("Label"):
        times = rows["timestamp_parsed"]
        table[label] = {
            "flows": len(rows),
            "days": sorted(rows["day"].unique(), key=list(DAY_DATES).index),
            "first": str(times.min()),
            "last": str(times.max()),
            "runs": count_runs(times),
        }
    ordered = frame.groupby("day", sort=False)["timestamp_parsed"].apply(
        lambda times: float((times.diff() < pd.Timedelta(0)).mean())
    )
    return {"classes": table, "share_out_of_time_order_by_day": ordered.to_dict()}


def audit_related_flows(frame: pd.DataFrame) -> dict:
    """Measure flows that share one connection identity, which a split could separate."""
    flow_ids = frame["Flow ID"]
    per_id = frame.groupby("Flow ID", sort=False).agg(
        size=("Flow ID", "size"),
        days=("day", "nunique"),
        classes=("is_benign", "nunique"),
    )
    return {
        "unique_flow_ids": int(flow_ids.nunique()),
        "rows_sharing_a_flow_id": int(per_id.loc[per_id["size"] > 1, "size"].sum()),
        "flow_ids_on_multiple_days": int((per_id["days"] > 1).sum()),
        "flow_ids_with_benign_and_attack": int((per_id["classes"] > 1).sum()),
    }


def audit_structural_duplicates(frame: pd.DataFrame) -> dict:
    """Find flows identical apart from timing.

    Exact matching misses repeats of the same behaviour, because timing values rarely
    match to the microsecond. Ignoring timing shows how much of each class is really
    the same flow repeated, which a split can place on both sides.
    """
    columns = [c for c in feature_columns() if c not in timing_columns()]
    hashes = row_hashes(frame, columns)
    primary = ~frame["attempted"]
    benign_hashes = set(hashes[frame["is_benign"]])
    shared_with_benign = hashes.isin(benign_hashes) & ~frame["is_benign"] & primary
    extra = frame.assign(extra=hashes.duplicated())
    return {
        "columns_compared": len(columns),
        "unique_vectors": int(hashes.nunique()),
        "extra_copy_share": float(hashes.duplicated().mean()),
        "extra_copy_share_by_label": extra[primary].groupby("Label")["extra"].mean().to_dict(),
        "unique_vectors_by_label": hashes[primary].groupby(frame["Label"]).nunique().to_dict(),
        "attack_rows_matching_benign_by_label": frame.loc[shared_with_benign, "Label"]
        .value_counts()
        .to_dict(),
    }


def audit_cross_family_values(frame: pd.DataFrame) -> dict:
    """Check whether attack families overlap, which would make a held-out family not unseen."""
    primary = frame[~frame["attempted"] & ~frame["is_benign"]]
    columns = [c for c in feature_columns() if c not in timing_columns()]
    hashes = row_hashes(primary, columns)
    families = primary["family"]
    result = {}
    for family in sorted(families.unique()):
        held_out = families == family
        seen = set(hashes[~held_out])
        result[family] = {
            "flows": int(held_out.sum()),
            "share_matching_other_families": float(hashes[held_out].isin(seen).mean()),
        }
    length = primary["Total Length of Bwd Packet"]
    return {
        "structural_overlap_by_family": result,
        "bwd_length_11595_by_label": primary.loc[length == 11595, "Label"].value_counts().to_dict(),
    }


def audit_redundant_columns(frame: pd.DataFrame) -> dict:
    """Find features that repeat each other.

    Values are compared as float64, so an integer column can match a float column.
    Redundant features matter because importance methods split credit between copies,
    which would make a SHAP audit misleading.
    """
    numeric = frame[feature_columns()].select_dtypes("number").astype("float64")
    numeric = numeric.replace([np.inf, -np.inf], np.nan)

    groups: dict[bytes, list[str]] = {}
    for column in numeric.columns:
        digest = hashlib.sha256(numeric[column].to_numpy().tobytes()).digest()
        groups.setdefault(digest, []).append(column)

    correlation = numeric.corr().abs()
    upper = np.triu(np.ones(correlation.shape, dtype=bool), k=1)
    pairs = correlation.where(upper).stack()
    high = pairs[pairs >= HIGH_CORRELATION].sort_values(ascending=False)
    return {
        "identical_groups": [group for group in groups.values() if len(group) > 1],
        "high_correlation_pairs": [
            {"first": first, "second": second, "correlation": float(value)}
            for (first, second), value in high.items()
        ],
    }


def audit_closed_world(frame: pd.DataFrame) -> dict:
    """Measure traffic types that contain no attacks at all.

    If a kind of traffic is always benign here, a model can learn that fact, and the
    false-positive rate is flattered by flows that were never difficult.
    """
    primary = frame[~frame["attempted"]]
    table = primary.groupby(["Protocol", "is_benign"]).size().unstack(fill_value=0)
    benign = primary[primary["is_benign"]]
    return {
        "by_protocol": {
            int(protocol): {"benign": int(row.get(True, 0)), "attack": int(row.get(False, 0))}
            for protocol, row in table.iterrows()
        },
        "benign_top_ports": {
            int(port): int(count)
            for port, count in benign["Dst Port"].value_counts().head(5).items()
        },
        "benign_tcp_flows": int((benign["Protocol"] == TCP_PROTOCOL).sum()),
    }


def audit_unusual_records(frame: pd.DataFrame) -> dict:
    """Describe records flagged by the validity checks, so each gets an explanation."""
    protocol_zero = frame[frame["Protocol"] == 0]
    negative = (frame["Fwd Header Length"] < 0) | (frame["Bwd Header Length"] < 0)
    zero_duration = frame["Flow Duration"] == 0
    infinite = np.isinf(frame["Flow Bytes/s"]) | np.isinf(frame["Flow Packets/s"])
    attacker_source = frame["Src IP"] == ATTACKER_ADDRESS
    return {
        "protocol_zero_flows": len(protocol_zero),
        "protocol_zero_by_label": protocol_zero["Label"].value_counts().to_dict(),
        "protocol_zero_with_port_zero": int(
            ((protocol_zero["Src Port"] == 0) & (protocol_zero["Dst Port"] == 0)).sum()
        ),
        "protocol_zero_top_sources": protocol_zero["Src IP"].value_counts().head(5).to_dict(),
        "negative_header_rows": int(negative.sum()),
        "negative_header_by_label": frame.loc[negative, "Label"].value_counts().to_dict(),
        "infinite_rows_with_zero_duration": int((infinite & zero_duration).sum()),
        "attacker_address_benign_flows": int((attacker_source & frame["is_benign"]).sum()),
        "attacker_address_total_flows": int(attacker_source.sum()),
    }


def audit_attempted_impact(frame: pd.DataFrame) -> dict:
    """Show how much of each attack the Attempted exclusion removes."""
    attacks = frame[~frame["is_benign"]]
    counts = attacks.groupby(["base_label", "attempted"]).size().unstack(fill_value=0)
    return {
        label: {
            "confirmed": int(row.get(False, 0)),
            "attempted": int(row.get(True, 0)),
            "excluded_share": float(row.get(True, 0) / row.sum()),
        }
        for label, row in counts.iterrows()
    }


def time_block_counts(flows: int) -> dict:
    train = int(flows * TIME_BLOCK_TRAIN_SHARE)
    validation = int(flows * TIME_BLOCK_VALIDATION_SHARE)
    return {"train": train, "validation": validation, "test": flows - train - validation}


def audit_split_feasibility(frame: pd.DataFrame) -> dict:
    """State what each planned split can and cannot evaluate, per class.

    Friday as the test day is the temporal candidate. Counts here describe feasibility
    only. Real splits are built in Milestone 3, after the design is reviewed.
    """
    primary = frame[~frame["attempted"]]
    test_day = list(DAY_DATES)[-1]
    train_rows = primary[primary["day"] != test_day]
    test_rows = primary[primary["day"] == test_day]
    train_labels = set(train_rows["Label"])
    train_families = set(train_rows["family"].dropna())

    per_class = {}
    for label, rows in primary[~primary["is_benign"]].groupby("Label"):
        blocks = time_block_counts(len(rows))
        family = ATTACK_FAMILIES[base_label(label)]
        per_class[label] = {
            "family": family,
            "flows": len(rows),
            "time_block": blocks,
            "time_block_multiclass_ok": blocks["test"] >= MIN_TEST_FLOWS,
            "in_friday_test": bool((rows["day"] == test_day).any()),
            "label_seen_before_friday": label in train_labels,
            "family_seen_before_friday": family in train_families,
        }

    train_hash = set(row_hashes(train_rows, feature_columns()))
    test_hash = row_hashes(test_rows, feature_columns())
    in_train = test_hash.isin(train_hash)
    return {
        "per_class": per_class,
        "friday_test_flows": len(test_rows),
        "friday_rows_with_vector_seen_earlier": int(in_train.sum()),
        "friday_rows_seen_earlier_by_label": test_rows.loc[in_train, "Label"]
        .value_counts()
        .to_dict(),
        "family_flows": primary["family"].value_counts().to_dict(),
    }


def run_audit(folder: Path) -> dict:
    """Run every check and return the results as plain data."""
    frame, files = audit_files(folder)
    return {
        "files": files,
        "dtypes": audit_dtypes(frame),
        "labels": audit_labels(frame),
        "attempted": audit_attempted(frame),
        "missing": audit_missing(frame),
        "validity": audit_validity(frame),
        "duplicates": audit_duplicates(frame),
        "zero_payload_selection": audit_zero_payload_selection(frame),
        "identity": audit_identity(frame),
        "univariate_auc": audit_univariate_auc(frame),
        "value_shortcuts": audit_value_shortcuts(frame),
        "time": audit_time(frame),
        "related_flows": audit_related_flows(frame),
        "split_feasibility": audit_split_feasibility(frame),
        "structural_duplicates": audit_structural_duplicates(frame),
        "cross_family": audit_cross_family_values(frame),
        "redundant_columns": audit_redundant_columns(frame),
        "closed_world": audit_closed_world(frame),
        "unusual_records": audit_unusual_records(frame),
        "attempted_impact": audit_attempted_impact(frame),
        "dataframe_memory_gib": round(frame.memory_usage(deep=True).sum() / 1024**3, 3),
    }


def to_plain(value: object) -> object:
    """Convert NumPy scalars so the results can be saved as JSON."""
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(f"Cannot save value of type {type(value).__name__}")


def save_results(results: dict, config: Config) -> Path:
    """Save JSON, manifest and generated tables. Each run gets its own folder."""
    run_id = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    output = config.paths.results / "audit" / run_id
    output.mkdir(parents=True)
    with (output / "dataset_audit.json").open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=2, default=to_plain)

    manifest = build_run_manifest(
        config.seed,
        config.source_path,
        dataset=config.dataset,
        split_strategy="none (audit only)",
        feature_schema_version=FEATURE_SCHEMA_VERSION,
    )
    write_run_manifest(manifest, output / "manifest.json")

    tables = render_tables(results, run_id, config.dataset.sha256)
    tables_path = config.paths.results.parent / "docs" / "dataset_audit_tables.md"
    tables_path.write_text(tables, encoding="utf-8")
    return output


def main() -> int:
    config = load_config()
    try:
        refuse_after_protection(config.paths.results, "The audit")
    except EvidenceProtectedError as error:
        print(f"[FAIL] {error}")
        return 1
    folder = config.paths.data_raw / config.dataset.extract_dir
    try:
        results = run_audit(folder)
    except (AuditError, OSError) as error:
        print(f"[FAIL] {error}")
        return 1

    output = save_results(results, config)
    print(f"Audit complete: {results['labels']['total_flows']} flows.")
    print(f"Saved to results/audit/{output.name} and docs/dataset_audit_tables.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
