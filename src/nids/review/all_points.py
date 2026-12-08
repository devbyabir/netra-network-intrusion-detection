"""Compare v2 with M5 at every operating point, not only the primary one.

M5's tie audit covered the primary point. Here each changed count is tested directly: it must lie
between the strict and inclusive counts at v2's own threshold, which only ties can explain.
"""

from pathlib import Path

import numpy as np

from nids.experiments.runner import ExperimentData, RunFolders
from nids.review.common import job_rows, read_json, write_json


def counts_at(point: dict) -> tuple[int, int]:
    flows = point["populations"]["all_flows"]
    return flows["false_positive"], flows["true_positive"]


def tie_bounds(scores: np.ndarray, target: np.ndarray, threshold: float) -> dict:
    """Return the counts possible if flows tied with the threshold could fall on either side."""
    benign, attack = scores[target == 0], scores[target == 1]
    return {
        "false_positives": [int((benign > threshold).sum()), int((benign >= threshold).sum())],
        "true_positives": [int((attack > threshold).sum()), int((attack >= threshold).sum())],
    }


def within_bounds(m5_counts: tuple[int, int], bounds: dict) -> bool:
    low_fp, high_fp = bounds["false_positives"]
    low_tp, high_tp = bounds["true_positives"]
    return low_fp <= m5_counts[0] <= high_fp and low_tp <= m5_counts[1] <= high_tp


def changed_points(m5_record: dict, v2_record: dict) -> list[str]:
    return [
        name
        for name, point in v2_record["operating_points"].items()
        if counts_at(point) != counts_at(m5_record["operating_points"][name])
    ]


def explain_change(data, key: str, name: str, m5_record: dict, v2_record: dict, v2: Path) -> dict:
    target = np.asarray(job_rows(data, v2_record["job"]["split"]).test_target)
    scores = np.load(v2 / "scores" / f"{key}.npy")
    point = v2_record["operating_points"][name]
    bounds = tie_bounds(scores, target, point["threshold"])
    m5_counts = counts_at(m5_record["operating_points"][name])
    return {
        "job": key,
        "operating_point": name,
        "m5_false_positives": m5_counts[0],
        "v2_false_positives": counts_at(point)[0],
        "m5_true_positives": m5_counts[1],
        "v2_true_positives": counts_at(point)[1],
        "bounds_at_v2_threshold": bounds,
        "m5_within_bounds": within_bounds(m5_counts, bounds),
    }


def compare_all_points(data: ExperimentData, m5: RunFolders, v2: Path) -> dict:
    """Compare every job. Explaining a change needs primary-policy rows, so others must not."""
    compared, changes = 0, []
    for path in sorted((v2 / "evaluation").glob("*.json")):
        m5_record, v2_record = read_json(m5.evaluation / path.name), read_json(path)
        compared += len(v2_record["operating_points"])
        for name in changed_points(m5_record, v2_record):
            if v2_record["job"]["scenario"] != "primary":
                raise OSError(f"{path.stem} changed outside the primary policy at {name}.")
            changes.append(explain_change(data, path.stem, name, m5_record, v2_record, v2))
    result = {
        "job_points_compared": compared,
        "changes": changes,
        "all_changes_within_tie_bounds": all(item["m5_within_bounds"] for item in changes),
    }
    write_json(result, v2 / "all_points_comparison.json")
    return result
