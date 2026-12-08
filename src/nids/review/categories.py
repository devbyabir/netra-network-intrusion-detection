"""Category and protocol reporting, built on scoring v2.

Three reporting categories are kept apart:

- Dataset-labelled Benign: not an attack by the dataset's labels, and not Attempted.
- Attempted/Ambiguous: the dataset's Attempted flows.
- Dataset-labelled Attack: an attack by the dataset's labels, and not Attempted.

These names describe dataset labels only: no PCAP was inspected. Categories change reporting,
never training labels.

The rate over the first two categories is called the combined non-attack alert rate. It equals
M5's "FPR overall" for the primary policy, but it is not a conventional FPR, because Attempted flows
are not known to be benign.
"""

from pathlib import Path

import numpy as np

from nids.data.splits import TEST
from nids.evaluation.metrics import wilson_interval
from nids.experiments.runner import RunFolders
from nids.models.pipeline import ExperimentData
from nids.review.common import read_json, write_json

PORTSCAN = "Portscan"
PROTOCOLS = {"tcp": 6, "udp": 17, "icmp": 1}
LOW_CONFIDENCE_FLOWS = 100
BUDGETS = {"fpr_0.01": 0.01, "fpr_0.001": 0.001}
THRESHOLD_FACTOR = 10
RECALL_DROP_LIMIT = 0.5
SCORE_CEILING = 1.0
DOMINANT_SCAN_PATTERNS = 2
EXPECTED_LOOKALIKE_FLOWS = 1129
EXPECTED_DOMINANT_PATTERN_FLOWS = 157795
EXPECTED_REVERSE_FLOWS = 644


class CategoryCountError(RuntimeError):
    """Raised when category counts do not add up, or a predeclared count is not reproduced."""


def rate(flagged: np.ndarray, members: np.ndarray) -> dict:
    hits, total = int((flagged & members).sum()), int(members.sum())
    return {
        "flows": total,
        "flagged": hits,
        "rate": hits / total if total else None,
        "interval": wilson_interval(hits, total) if total else None,
        "low_confidence": total < LOW_CONFIDENCE_FLOWS,
    }


def category_masks(target: np.ndarray, attempted: np.ndarray) -> dict[str, np.ndarray]:
    masks = {
        "dataset_labelled_benign": (target == 0) & ~attempted,
        "attempted_ambiguous": attempted,
        "dataset_labelled_attack": (target == 1) & ~attempted,
    }
    if sum(int(mask.sum()) for mask in masks.values()) != len(target):
        raise CategoryCountError("Categories do not add up to the population.")
    return masks


def dominant_scan_lookalikes(data: ExperimentData) -> np.ndarray:
    """Mark dataset-labelled benign flows sharing the two dominant Friday scan patterns."""
    frame = data.frame
    labels = frame["analysis_label"].to_numpy()
    patterns = data.hashes.structural
    values, counts = np.unique(patterns[labels == PORTSCAN], return_counts=True)
    dominant = values[np.argsort(counts, kind="stable")[-DOMINANT_SCAN_PATTERNS:]]
    benign = (frame["binary_target"].to_numpy() == 0) & ~frame["attempted"].to_numpy()
    return np.isin(patterns, dominant) & benign


def protocol_groups(protocol: np.ndarray) -> dict[str, np.ndarray]:
    groups = {name: protocol == code for name, code in PROTOCOLS.items()}
    groups["other"] = ~np.isin(protocol, list(PROTOCOLS.values()))
    return groups


def protocol_rates(flagged, masks: dict, protocol: np.ndarray) -> dict:
    non_attack = masks["dataset_labelled_benign"] | masks["attempted_ambiguous"]
    results = {}
    for name, group in protocol_groups(protocol).items():
        results[name] = {
            "flows": int(group.sum()),
            "dataset_labelled_benign_fpr": rate(flagged, masks["dataset_labelled_benign"] & group),
            "attempted_alert_rate": rate(flagged, masks["attempted_ambiguous"] & group),
            "combined_non_attack_alert_rate": rate(flagged, non_attack & group),
            "dataset_labelled_attack_recall": rate(
                flagged, masks["dataset_labelled_attack"] & group
            ),
        }
    if sum(item["flows"] for item in results.values()) != len(protocol):
        raise CategoryCountError("Protocol groups do not add up to the population.")
    return results


def experimental_status(point: dict, budget: float, scan_scores, threshold: float) -> dict | None:
    """Apply the predeclared reporting rule for Portscan operating points.

    Experimental if a headline measure exceeds its budget, or if Portscan recall falls by more
    than half when the threshold rises tenfold. This is this project's reporting rule, not a
    general scientific definition.
    """
    if not len(scan_scores):
        return None
    recall = float((scan_scores > threshold).mean())
    raised = threshold * THRESHOLD_FACTOR
    recall_raised = float((scan_scores > raised).mean())
    measures = {
        "dataset_labelled_benign_fpr": point["dataset_labelled_benign_fpr"]["rate"],
        "m5_historical_overall_fpr": point["combined_non_attack_alert_rate"]["rate"],
        "m5_historical_tcp_fpr": point["protocols"]["tcp"]["combined_non_attack_alert_rate"][
            "rate"
        ],
    }
    exceeded = sorted(k for k, v in measures.items() if v is not None and v > budget)
    fragile = recall > 0 and recall_raised < recall * RECALL_DROP_LIMIT
    return {
        "portscan_flows": int(len(scan_scores)),
        "portscan_recall": recall,
        "portscan_recall_threshold_x10": recall_raised,
        "threshold_x10_at_or_above_score_ceiling": bool(raised >= SCORE_CEILING),
        "budget": budget,
        "measures_exceeding_budget": exceeded,
        "recall_more_than_halved_at_threshold_x10": bool(fragile),
        "experimental": bool(exceeded or fragile),
    }


def operating_point(
    scores: np.ndarray,
    threshold: float,
    masks: dict,
    protocol: np.ndarray,
    sub_rows: dict,
    budget: float | None,
    scans: np.ndarray,
) -> dict:
    flagged = scores > threshold
    every = np.ones(len(scores), dtype=bool)
    non_attack = masks["dataset_labelled_benign"] | masks["attempted_ambiguous"]
    tied = scores == threshold
    point = {
        "threshold": threshold,
        "dataset_labelled_benign_fpr": rate(flagged, masks["dataset_labelled_benign"]),
        "attempted_alert_rate": rate(flagged, masks["attempted_ambiguous"]),
        "combined_non_attack_alert_rate": rate(flagged, non_attack),
        "overall_alert_rate": rate(flagged, every),
        "dataset_labelled_attack_recall": rate(flagged, masks["dataset_labelled_attack"]),
        "protocols": protocol_rates(flagged, masks, protocol),
        "sub_rows": {name: rate(flagged, mask) for name, mask in sub_rows.items()},
        "flows_tied_with_threshold": {
            name: int((tied & mask).sum()) for name, mask in masks.items()
        },
    }
    if budget is not None:
        point["portscan_status"] = experimental_status(point, budget, scores[scans], threshold)
    return point


def job_categories(data: ExperimentData, key: str, v2: Path, job: dict) -> dict:
    frame = data.frame
    rows = data.splits[job["split"]].roles[TEST]
    selected = frame.iloc[rows]
    target = selected["binary_target"].to_numpy()
    masks = category_masks(target, selected["attempted"].to_numpy())
    sub_rows = {
        "reverse_flows": selected["reverse_scan_flow"].to_numpy()
        & masks["dataset_labelled_benign"],
        "lookalike_flows": dominant_scan_lookalikes(data)[rows],
    }
    scores = np.load(v2 / "scores" / f"{key}.npy")
    thresholds = read_json(v2 / "thresholds" / f"{key}.json")
    protocol = selected["Protocol"].to_numpy()
    scans = selected["analysis_label"].to_numpy() == PORTSCAN
    points = {
        name: operating_point(
            scores, item["threshold"], masks, protocol, sub_rows, BUDGETS.get(name), scans
        )
        for name, item in thresholds.items()
    }
    return {"job": job, "test_flows": int(len(rows)), "operating_points": points}


def lookalike_scope(data: ExperimentData) -> dict:
    """Count each lookalike definition used across milestones, so every number keeps its scope."""
    frame = data.frame
    rows = data.splits["friday_calibrated"].roles[TEST]
    patterns = data.hashes.structural
    attempted = frame["attempted"].to_numpy()
    benign_with_attempted = frame["binary_target"].to_numpy() == 0
    shared = np.isin(patterns, patterns[frame["analysis_label"].to_numpy() == PORTSCAN])
    groups = {
        "two_dominant_patterns": dominant_scan_lookalikes(data),
        "any_shared_pattern": shared & benign_with_attempted & ~attempted,
        "any_shared_pattern_with_attempted": shared & benign_with_attempted,
    }
    return {
        name: {"whole_week": int(mask.sum()), "friday_test_rows": int(mask[rows].sum())}
        for name, mask in groups.items()
    }


def check_sub_row_counts(counts: dict) -> None:
    """Stop unless each predeclared count is reproduced on the population it was defined on."""
    expected = {
        "lookalike_flows_whole_week": EXPECTED_LOOKALIKE_FLOWS,
        "dominant_scan_pattern_flows": EXPECTED_DOMINANT_PATTERN_FLOWS,
        "reverse_flows_friday": EXPECTED_REVERSE_FLOWS,
    }
    wrong = {name: counts[name] for name, value in expected.items() if counts[name] != value}
    if wrong:
        raise CategoryCountError(f"Expected {expected}, found {wrong}.")


def verify_sub_row_counts(data: ExperimentData) -> dict:
    """Count the sub-rows. M3 defined 1,129 lookalikes over the week, and most are not on Friday."""
    frame = data.frame
    rows = data.splits["friday_calibrated"].roles[TEST]
    benign = (frame["binary_target"].to_numpy() == 0) & ~frame["attempted"].to_numpy()
    reverse = frame["reverse_scan_flow"].to_numpy()
    lookalikes = dominant_scan_lookalikes(data)
    scans = data.hashes.structural[frame["analysis_label"].to_numpy() == PORTSCAN]
    sizes = np.sort(np.unique(scans, return_counts=True)[1])[-DOMINANT_SCAN_PATTERNS:]
    counts = {
        "lookalike_flows_whole_week": int(lookalikes.sum()),
        "lookalike_flows_friday": int(lookalikes[rows].sum()),
        "dominant_scan_pattern_flows": int(sizes.sum()),
        "reverse_flows_friday": int(reverse[rows].sum()),
        "reverse_flows_in_dataset_labelled_benign": int((reverse & benign)[rows].sum()),
    }
    check_sub_row_counts(counts)
    return counts


def categories_for_scenario(data: ExperimentData, m5: RunFolders, v2: Path, scenario: str) -> int:
    output = v2 / "categories"
    written = 0
    for path in sorted((v2 / "evaluation").glob(f"*__{scenario}__binary__*.json")):
        job = read_json(path)["job"]
        write_json(job_categories(data, path.stem, v2, job), output / path.name)
        written += 1
    return written
