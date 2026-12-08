"""The frozen evaluation package.

Everything that could change a test result is hashed before any test row is scored: models,
thresholds, data, splits, schema and configuration. The evaluate stage verifies the package
before and after it runs, and refuses to continue if anything differs.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from nids.data.features import FEATURE_SET_EXCLUSIONS, get_feature_columns
from nids.data.schema import FEATURE_SCHEMA_VERSION
from nids.reproducibility import file_sha256, settings_sha256


class PackageIntegrityError(RuntimeError):
    """Raised when the package is missing, or differs from what was frozen."""


@dataclass(frozen=True)
class PackageInputs:
    """The files outside the run folder that define an experiment."""

    dataset_archive: Path
    dataset_sha256: str
    policy_file: Path
    experiment_config_file: Path
    base_config_file: Path
    split_assignments: Path


def feature_schema_record() -> dict:
    return {
        "version": FEATURE_SCHEMA_VERSION,
        "feature_sets": {
            name: settings_sha256({"columns": get_feature_columns(name)})
            for name in FEATURE_SET_EXCLUSIONS
        },
    }


def folder_hashes(folder: Path, pattern: str) -> dict[str, str]:
    return {path.name: file_sha256(path) for path in sorted(folder.glob(pattern))}


def build_package(inputs: PackageInputs, root: Path, models: Path) -> dict:
    return {
        "dataset": {
            "pinned_sha256": inputs.dataset_sha256,
            "archive_sha256": file_sha256(inputs.dataset_archive),
        },
        "preprocessing_config_sha256": file_sha256(inputs.policy_file),
        "experiment_config_sha256": file_sha256(inputs.experiment_config_file),
        "base_config_sha256": file_sha256(inputs.base_config_file),
        "feature_schema": feature_schema_record(),
        "split_assignments_sha256": file_sha256(inputs.split_assignments),
        "selections": folder_hashes(root / "selection", "*.json"),
        "thresholds_and_fit_records": folder_hashes(root / "fitted", "*.json"),
        "model_artifacts": folder_hashes(models, "*.joblib"),
    }


def freeze_path(root: Path) -> Path:
    return root / "evaluation_package.json"


def freeze_package(inputs: PackageInputs, root: Path, models: Path) -> dict:
    package = build_package(inputs, root, models)
    if package["dataset"]["pinned_sha256"] != package["dataset"]["archive_sha256"]:
        raise PackageIntegrityError("The dataset archive does not match its pinned SHA-256.")
    freeze_path(root).write_text(json.dumps(package, indent=2), encoding="utf-8")
    return package


def differences(frozen: dict, current: dict) -> list[str]:
    return [key for key in frozen if frozen[key] != current.get(key)]


def verify_package(inputs: PackageInputs, root: Path, models: Path) -> str:
    """Compare everything with the frozen package. Returns the package's own hash."""
    path = freeze_path(root)
    if not path.exists():
        raise PackageIntegrityError("Run the fit stage first: no frozen package exists.")
    frozen = json.loads(path.read_text(encoding="utf-8"))
    changed = differences(frozen, build_package(inputs, root, models))
    if changed:
        raise PackageIntegrityError(f"Frozen package items changed: {changed}")
    return file_sha256(path)
