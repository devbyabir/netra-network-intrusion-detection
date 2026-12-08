"""Shared helpers for the review stages."""

import hashlib
import json
import tomllib
from dataclasses import dataclass
from pathlib import Path

import joblib
import numpy as np

from nids.data.splits import BINARY, TEST, VALIDATION
from nids.evaluation.metrics import threshold_for_best_f1, threshold_for_fpr
from nids.experiments.runner import RunFolders
from nids.models.pipeline import ExperimentData, fit_rows, targets

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REVIEW_CONFIG = PROJECT_ROOT / "configs" / "scoring_review.toml"


class ProtectedOutputError(RuntimeError):
    """Raised when a review stage is pointed at a protected folder."""


def load_review_config(path: Path = REVIEW_CONFIG) -> dict:
    with path.open("rb") as file:
        return tomllib.load(file)


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(value: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True), encoding="utf-8")


def array_sha256(values: np.ndarray) -> str:
    """Hash exact bytes, so a change in the last bit of one score is seen."""
    return hashlib.sha256(np.ascontiguousarray(values, dtype=np.float64).tobytes()).hexdigest()


def require_new_folder(folder: Path, results: Path) -> None:
    """Refuse an output folder holding M1 to M5 evidence."""
    protected = {"audit", "label_review", "splits", "m4", "m5"}
    resolved = folder.resolve()
    for name in protected:
        base = (results / name).resolve()
        if resolved == base or base in resolved.parents:
            raise ProtectedOutputError(f"Output folder is protected: {folder}")


@dataclass(frozen=True)
class JobRows:
    calibration: np.ndarray
    calibration_target: np.ndarray
    test: np.ndarray
    test_target: np.ndarray


def job_rows(data: ExperimentData, split_name: str) -> JobRows:
    split = data.splits[split_name]
    calibration = fit_rows(data, BINARY, split, VALIDATION)
    test = split.roles[TEST]
    return JobRows(
        calibration, targets(data, BINARY, calibration), test, targets(data, BINARY, test)
    )


def thresholds_from_scores(target: np.ndarray, scores: np.ndarray, budgets: list[float]) -> dict:
    """Set operating points from calibration scores, by M5's rules."""
    benign, attack = scores[target == 0], scores[target == 1]
    values = {f"fpr_{budget}": threshold_for_fpr(benign, budget) for budget in budgets}
    values["best_f1"] = threshold_for_best_f1(target, scores)
    return {
        name: {
            "threshold": value,
            "validation_fpr": float((benign > value).mean()),
            "validation_recall": float((attack > value).mean()),
        }
        for name, value in values.items()
    }


def load_frozen_model(folders: RunFolders, key: str):
    """Load a frozen model into memory. The file itself is only read."""
    return joblib.load(folders.models / f"{key}.joblib")


def job_of(folders: RunFolders, key: str) -> dict:
    return read_json(folders.fitted / f"{key}.json")["job"]
