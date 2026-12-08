"""Checks that back the Milestone 4 evidence report.

Run with: python -m nids.models.run --stage evidence

These only describe what happened. None of them changes a model, threshold or split.
"""

import hashlib
import json

import numpy as np
import pandas as pd

from nids.data.splits import TEST, TRAIN, VALIDATION, Split
from nids.models.pipeline import ExperimentData, RunPaths, save_json
from nids.models.settings import ModelSettings

GROUP_COLUMNS = ["original_label", "day"]
MICROSECONDS = "us"


def flow_end_times(frame: pd.DataFrame) -> pd.Series:
    """A flow's timestamp marks its start, so its end adds the flow's duration."""
    return frame["timestamp_parsed"] + pd.to_timedelta(frame["Flow Duration"], unit=MICROSECONDS)


def boundary_overlap(frame: pd.DataFrame, split: Split) -> dict:
    """Count flows still running when the next block in their group begins."""
    ends = flow_end_times(frame)
    result = {}
    for earlier, later in ((TRAIN, VALIDATION), (VALIDATION, TEST)):
        rows = frame.iloc[split.roles[later]]
        first = rows.groupby(GROUP_COLUMNS)["timestamp_parsed"].min().rename("first")
        before = frame.iloc[split.roles[earlier]][GROUP_COLUMNS].copy()
        before["end"] = ends.iloc[split.roles[earlier]]
        joined = before.join(first, on=GROUP_COLUMNS, how="inner")
        result[f"{earlier}_flows_running_into_{later}"] = int(
            (joined["end"] >= joined["first"]).sum()
        )
    return result


def class_counts(frame: pd.DataFrame, split: Split) -> dict:
    labels = frame["analysis_label"].to_numpy()
    counts = {}
    for role in (TRAIN, VALIDATION, TEST):
        values, totals = np.unique(labels[split.roles[role]], return_counts=True)
        counts[role] = {str(v): int(t) for v, t in zip(values, totals, strict=True)}
    return counts


def group_block(split: Split, label: str) -> dict | None:
    return next((r for r in split.block_records if r["label"] == label), None)


def class_duration_seconds(frame: pd.DataFrame, label: str) -> float:
    times = frame.loc[frame["analysis_label"] == label, "timestamp_parsed"]
    return (times.max() - times.min()).total_seconds()


def gap_evidence(data: ExperimentData) -> dict:
    frame = data.frame
    splits = data.splits
    return {
        "maximum_flow_duration_seconds": float(frame["Flow Duration"].max() / 1e6),
        "goldeneye_duration_seconds": class_duration_seconds(frame, "DoS GoldenEye"),
        "sql_injection_duration_seconds": class_duration_seconds(
            frame, "Web Attack - SQL Injection"
        ),
        "boundary_overlap": {
            name: boundary_overlap(frame, splits[name])
            for name in ("time_blocked_gap0", "time_blocked_gap120", "time_blocked_gap300")
        },
        "class_counts": {
            name: class_counts(frame, splits[name])
            for name in ("time_blocked_gap120", "time_blocked_gap300")
        },
        "goldeneye_blocks": {
            name: group_block(splits[name], "DoS GoldenEye")
            for name in ("time_blocked_gap120", "time_blocked_gap300")
        },
    }


def reverse_flow_evidence(data: ExperimentData) -> dict:
    frame = data.frame
    flagged = frame[frame["reverse_scan_flow"]]
    friday_test = data.splits["friday_holdout"].roles[TEST]
    return {
        "flagged_flows": len(flagged),
        "labels_preserved": flagged["original_label"].value_counts().to_dict(),
        "binary_targets": flagged["binary_target"].value_counts().to_dict(),
        "in_friday_test": int(frame["reverse_scan_flow"].to_numpy()[friday_test].sum()),
    }


def file_sha256(path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def freeze_evidence(paths: RunPaths) -> dict:
    """Show that model files predate the freeze, and that frozen files still match it."""
    frozen = json.loads(paths.freeze_file.read_text(encoding="utf-8"))["files"]
    freeze_time = paths.freeze_file.stat().st_mtime
    models = sorted(paths.models.glob("*.joblib"))
    newest_model = max(path.stat().st_mtime for path in models)
    return {
        "frozen_files": len(frozen),
        "freeze_sha256": file_sha256(paths.freeze_file),
        "model_files": len(models),
        "models_written_after_freeze": sum(p.stat().st_mtime > freeze_time for p in models),
        "seconds_from_newest_model_to_freeze": round(freeze_time - newest_model, 1),
        "evaluation_files": len(list(paths.evaluation.glob("*.json"))),
        "evaluations_older_than_freeze": sum(
            p.stat().st_mtime < freeze_time for p in paths.evaluation.glob("*.json")
        ),
        "model_files_sha256": hashlib.sha256(
            "".join(file_sha256(path) for path in models).encode()
        ).hexdigest(),
    }


def run_evidence(data: ExperimentData, settings: ModelSettings, paths: RunPaths) -> None:
    save_json(
        {
            "gap": gap_evidence(data),
            "reverse_flows": reverse_flow_evidence(data),
            "freeze": freeze_evidence(paths),
        },
        paths.root / "evidence_checks.json",
    )
