"""Seed control and run manifests.

A manifest records what produced a result: the configuration, seed and library
versions. Every reported metric must be traceable to one.
"""

import hashlib
import json
import platform
import random
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

import numpy as np

from nids.config import DatasetConfig

TRACKED_PACKAGES = ("numpy", "pandas", "scikit-learn", "pyarrow")


def set_global_seed(seed: int) -> None:
    """Seed Python's and NumPy's global random generators.

    scikit-learn estimators should still receive `random_state` explicitly, because
    that keeps each model's randomness independent of the order code runs in.
    """
    random.seed(seed)
    np.random.seed(seed)


def file_sha256(path: Path) -> str:
    """Return a file's SHA-256 hash, reading in chunks so large files fit in memory."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def package_versions(names: tuple[str, ...] = TRACKED_PACKAGES) -> dict[str, str | None]:
    """Return installed versions, using None for a package that is not installed."""
    versions: dict[str, str | None] = {}
    for name in names:
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def settings_sha256(settings: dict) -> str:
    """Hash a settings dictionary so that key order does not change the result."""
    canonical = json.dumps(settings, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def build_run_manifest(
    seed: int,
    config_path: Path,
    dataset: DatasetConfig | None = None,
    preprocessing: dict | None = None,
    split_strategy: str | None = None,
    model_config: dict | None = None,
    feature_schema_version: str | None = None,
) -> dict:
    """Describe a run. Items that do not apply to a run are recorded as None.

    Absolute paths are left out on purpose: manifests may be published, and a full
    path would expose the local username.
    """
    return {
        "created_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "seed": seed,
        "config_file": Path(config_path).name,
        "config_sha256": file_sha256(config_path),
        "dataset_name": dataset.name if dataset else None,
        "dataset_version": dataset.version if dataset else None,
        "dataset_source": dataset.url if dataset else None,
        "dataset_sha256": dataset.sha256 if dataset else None,
        "preprocessing_sha256": settings_sha256(preprocessing) if preprocessing else None,
        "split_strategy": split_strategy,
        "model_config": model_config,
        "feature_schema_version": feature_schema_version,
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "packages": package_versions(),
    }


def write_run_manifest(manifest: dict, output_path: Path) -> None:
    """Save a manifest as JSON, refusing to overwrite an earlier run's record."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("x", encoding="utf-8") as file:
        json.dump(manifest, file, indent=2, sort_keys=True)
