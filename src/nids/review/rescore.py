"""Scoring v2: score frozen M5 models deterministically, into a separate folder.

Models are unchanged. Thresholds are recomputed by M5's rules from the same calibration rows,
because M5's thresholds came from thread-ordered scores and cannot be compared bit for bit with
deterministic ones. Comparison stays `score > threshold`, so ties at a threshold are not flagged.
M5 results are read for comparison and are never written.
"""

import json
import time
from pathlib import Path

import numpy as np

from nids.data.splits import TRAIN
from nids.experiments.runner import PORTSCAN_LABELS, RunFolders, label_against_benign
from nids.models.pipeline import ExperimentData, evaluate_binary
from nids.models.scoring import deterministic_scores, scoring_method_name
from nids.models.settings import ModelSettings
from nids.reproducibility import file_sha256
from nids.review.common import (
    PROJECT_ROOT,
    array_sha256,
    job_rows,
    load_frozen_model,
    read_json,
    thresholds_from_scores,
    write_json,
)

PRIMARY_POINT = "fpr_0.01"
ALL_THREADS = -1
SCENARIOS = (
    "primary",
    "attempted_excluded",
    "attempted_category_specific",
    "protocol_zero_included",
)
SCORING_RULES = (
    "Float64 scores, never rounded. Flagged means score > threshold, so tied flows are not "
    "flagged. See docs/scoring_semantics.md."
)
CODE_FILES = (
    "src/nids/models/scoring.py",
    "src/nids/review/rescore.py",
    "src/nids/review/common.py",
    "src/nids/review/gate.py",
    "configs/scoring_review.toml",
)


def binary_keys(folders: RunFolders, scenario: str) -> list[str]:
    return [path.stem for path in sorted(folders.evaluation.glob(f"*__{scenario}__binary__*.json"))]


def score_job(
    data: ExperimentData,
    settings: ModelSettings,
    m5: RunFolders,
    key: str,
    output: Path,
    threads: int,
    keep_outputs: bool,
) -> None:
    """Score one job. A repeat run keeps hashes only, to compare with the first run."""
    hash_path = output / "hashes" / f"{key}.json"
    if hash_path.exists():
        return
    record = read_json(m5.fitted / f"{key}.json")
    job = record["job"]
    split = data.splits[job["split"]]
    rows = job_rows(data, job["split"])
    model = load_frozen_model(m5, key)
    frame = data.frame
    calibration = deterministic_scores(model, frame.iloc[rows.calibration], threads)
    thresholds = thresholds_from_scores(
        rows.calibration_target, calibration, settings.run["fpr_budgets"]
    )
    scores = deterministic_scores(model, frame.iloc[rows.test], threads)
    if keep_outputs:
        results = evaluate_binary(
            data, settings, split, {"thresholds": thresholds}, scores, rows.test, split.roles[TRAIN]
        )
        labels = frame["analysis_label"].to_numpy()[rows.test]
        for name, item in thresholds.items():
            results["operating_points"][name]["portscan_against_benign"] = label_against_benign(
                labels, rows.test_target, scores > item["threshold"], PORTSCAN_LABELS, []
            )
        results["job"] = job
        results["calibration_method"] = record["calibration_method"]
        results["scoring_method"] = scoring_method_name(model)
        results["scoring_rules"] = SCORING_RULES
        write_json(results, output / "evaluation" / f"{key}.json")
        write_json(thresholds, output / "thresholds" / f"{key}.json")
        (output / "scores").mkdir(parents=True, exist_ok=True)
        np.save(output / "scores" / f"{key}.npy", scores)
    write_json(
        {
            "calibration_scores_sha256": array_sha256(calibration),
            "test_scores_sha256": array_sha256(scores),
            "thresholds_hex": {k: float(v["threshold"]).hex() for k, v in thresholds.items()},
        },
        hash_path,
    )
    print(f"  scored {key}", flush=True)


def tie_range(audit: dict, key: str, saved_fp: int, saved_tp: int) -> dict:
    """Return the counts M5's audit allowed. With no tied flows, only the saved count fits."""
    job = audit["tied_jobs"].get(key)
    if job is None:
        return {"fp": [saved_fp, saved_fp], "tp": [saved_tp, saved_tp]}
    return {
        "fp": [job["false_positives_low"], job["false_positives_high"]],
        "tp": [job["true_positives_low"], job["true_positives_high"]],
    }


def compare_job(key: str, m5_record: dict, v2_record: dict, audit: dict) -> dict:
    old = m5_record["operating_points"][PRIMARY_POINT]
    new = v2_record["operating_points"][PRIMARY_POINT]
    old_flows, new_flows = old["populations"]["all_flows"], new["populations"]["all_flows"]
    allowed = tie_range(audit, key, old_flows["false_positive"], old_flows["true_positive"])
    fp, tp = new_flows["false_positive"], new_flows["true_positive"]
    return {
        "m5_threshold": old["threshold"],
        "v2_threshold": new["threshold"],
        "m5_false_positives": old_flows["false_positive"],
        "v2_false_positives": fp,
        "m5_true_positives": old_flows["true_positive"],
        "v2_true_positives": tp,
        "allowed_false_positives": allowed["fp"],
        "allowed_true_positives": allowed["tp"],
        "within_m5_tie_bounds": allowed["fp"][0] <= fp <= allowed["fp"][1]
        and allowed["tp"][0] <= tp <= allowed["tp"][1],
        "calibration_fpr": new["validation_fpr"],
    }


def compare_with_m5(output: Path, m5: RunFolders) -> dict:
    audit = read_json(m5.root / "evidence_checks.json")["rescoring_audit"]
    jobs = {}
    for path in sorted((output / "evaluation").glob("*.json")):
        m5_record = read_json(m5.evaluation / path.name)
        jobs[path.stem] = compare_job(path.stem, m5_record, read_json(path), audit)
    outside = sorted(k for k, v in jobs.items() if not v["within_m5_tie_bounds"])
    over_budget = sorted(k for k, v in jobs.items() if v["calibration_fpr"] > 0.01)
    changed = sorted(
        k
        for k, v in jobs.items()
        if v["m5_false_positives"] != v["v2_false_positives"]
        or v["m5_true_positives"] != v["v2_true_positives"]
    )
    result = {
        "jobs": len(jobs),
        "jobs_outside_m5_tie_bounds": outside,
        "jobs_over_budget_on_calibration": over_budget,
        "jobs_changed_from_m5": changed,
        "details": jobs,
    }
    write_json(result, output / "comparison_to_m5.json")
    return result


def compare_runs(first: Path, second: Path) -> dict:
    """Compare two full runs through their hashes."""
    names = sorted(path.name for path in (first / "hashes").glob("*.json"))
    other = sorted(path.name for path in (second / "hashes").glob("*.json"))
    different = [
        name
        for name in names
        if name in other
        and read_json(first / "hashes" / name) != read_json(second / "hashes" / name)
    ]
    return {
        "jobs": len(names),
        "jobs_in_repeat": len(other),
        "different_jobs": different,
        "identical": names == other and not different,
    }


def hash_folder(folder: Path, pattern: str) -> dict:
    return {path.name: file_sha256(path) for path in sorted(folder.glob(pattern))}


def freeze_v2(output: Path, m5: RunFolders, manifest_sha256: str) -> dict:
    """Record what v2 is built on and what it produced."""
    package = {
        "version": "m5_v2",
        "built_on_m5_package_sha256": file_sha256(m5.root / "evaluation_package.json"),
        "evidence_manifest_sha256": manifest_sha256,
        "scoring_rules": SCORING_RULES,
        "code_sha256": {name: file_sha256(PROJECT_ROOT / name) for name in CODE_FILES},
        "thresholds": hash_folder(output / "thresholds", "*.json"),
        "evaluation": hash_folder(output / "evaluation", "*.json"),
        "scores": hash_folder(output / "scores", "*.npy"),
    }
    path = output / "v2_package.json"
    path.write_text(json.dumps(package, indent=2, sort_keys=True), encoding="utf-8")
    return {"files": sum(len(package[k]) for k in ("thresholds", "evaluation", "scores"))}


def elapsed_note(started: float) -> float:
    return round(time.perf_counter() - started, 1)
